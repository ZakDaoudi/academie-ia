"""API de la plateforme Académie IA (FastAPI) et service de l'interface web."""

import logging
from contextlib import asynccontextmanager
from dataclasses import asdict
from importlib.resources import files
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from academie.config import get_settings
from academie.content import load_content
from academie.llm import LlmNotConfiguredError, chat_extra, openai_client
from academie.promptlab import PromptLab
from academie.ratelimit import RateLimiter, client_ip
from academie.retrieval import EmbeddingIndex, Retriever
from academie.store import TEAMS, Store, valid_uuid
from academie.tutor import Tutor

log = logging.getLogger("academie")
STATIC = Path(str(files("academie.api").joinpath("static")))


def build_state(app: FastAPI) -> None:
    s = get_settings()
    content = load_content(s.content_dir)
    store = Store(Path(s.data_dir) / "academie.db", list(content.modules))
    store.purge(s.retention_days)
    store.seed_demo()

    client, embeddings = None, None
    try:
        client = openai_client(s)
        embeddings = EmbeddingIndex(
            content.sections,
            client,
            s.azure_openai_embedding_deployment,
            Path(s.data_dir) / "embeddings.json",
        )
    except LlmNotConfiguredError:
        log.warning("Azure OpenAI non configuré : tuteur et atelier en mode dégradé")
    except Exception:  # noqa: BLE001 — l'application démarre même si le service est indisponible
        log.exception("Embeddings indisponibles : recherche lexicale seule")

    extra = chat_extra(s)
    app.state.content = content
    app.state.store = store
    app.state.retriever = Retriever(content.sections, embeddings)
    app.state.tutor = Tutor(app.state.retriever, client, s.azure_openai_chat_deployment, extra)
    app.state.lab = PromptLab(client, s.azure_openai_chat_deployment, extra)
    app.state.limiter = RateLimiter(s.llm_per_ip, s.llm_window_s, s.llm_daily)


@asynccontextmanager
async def lifespan(app: FastAPI):
    build_state(app)
    yield


app = FastAPI(
    title="Académie IA",
    description="Plateforme d'acculturation à l'IA générative : parcours, tuteur, atelier, "
    "tableau de bord d'adoption.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    if not request.url.path.startswith("/api/docs"):
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
            "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
    return response


def _limit(request: Request) -> None:
    ok, retry = request.app.state.limiter.check(client_ip(request))
    if not ok:
        raise HTTPException(
            429, "Trop de demandes : réessayez dans un instant.", {"Retry-After": str(retry)}
        )


def _learner(request: Request, learner_id: str | None) -> str | None:
    """Identifiant d'apprenant valide et connu, sinon None (usage anonyme sans suivi)."""
    if learner_id and valid_uuid(learner_id) and request.app.state.store.exists(learner_id):
        return learner_id
    return None


# --- santé ---------------------------------------------------------------------------------
@app.get("/health", include_in_schema=False)
def health():
    return {"status": "ok"}


@app.get("/version")
def version(request: Request):
    return {"version": get_settings().git_sha, "recherche": request.app.state.retriever.mode}


# --- contenu -------------------------------------------------------------------------------
@app.get("/api/modules")
def modules(request: Request):
    c = request.app.state.content
    return [
        {
            "id": m.id,
            "title": m.title,
            "duration": m.duration,
            "objectives": m.objectives,
            "sections": [{"id": s.id, "title": s.title} for s in m.sections],
            "quiz_questions": len(c.quiz.get(m.id, [])),
        }
        for m in c.modules.values()
    ]


@app.get("/api/modules/{module_id}")
def module(module_id: str, request: Request):
    m = request.app.state.content.modules.get(module_id)
    if not m:
        raise HTTPException(404, "Module inconnu")
    return {
        "id": m.id,
        "title": m.title,
        "duration": m.duration,
        "objectives": m.objectives,
        "sections": [{"id": s.id, "title": s.title, "html": s.html} for s in m.sections],
    }


@app.get("/api/teams")
def teams():
    return TEAMS


# --- apprenants ----------------------------------------------------------------------------
class LearnerIn(BaseModel):
    learner_id: str
    team: str


@app.post("/api/learners", status_code=201)
def register(body: LearnerIn, request: Request):
    if not valid_uuid(body.learner_id):
        raise HTTPException(422, "Identifiant invalide")
    if body.team not in TEAMS:
        raise HTTPException(422, "Équipe inconnue")
    request.app.state.store.register(body.learner_id, body.team)
    return {"learner_id": body.learner_id, "team": body.team}


@app.get("/api/progress/{learner_id}")
def progress(learner_id: str, request: Request):
    if not _learner(request, learner_id):
        raise HTTPException(404, "Apprenant inconnu")
    return request.app.state.store.progress(learner_id)


class ModuleDone(BaseModel):
    learner_id: str
    module_id: str


@app.post("/api/progress/module-done", status_code=204)
def module_done(body: ModuleDone, request: Request):
    if body.module_id not in request.app.state.content.modules:
        raise HTTPException(404, "Module inconnu")
    lid = _learner(request, body.learner_id)
    if not lid:
        raise HTTPException(404, "Apprenant inconnu")
    store = request.app.state.store
    if body.module_id not in store.progress(lid)["modules_done"]:
        store.add_event(lid, "module_done", body.module_id)


# --- quiz (déterministe) -------------------------------------------------------------------
@app.get("/api/quiz/{module_id}")
def quiz(module_id: str, request: Request):
    questions = request.app.state.content.quiz.get(module_id)
    if not questions:
        raise HTTPException(404, "Quiz inconnu")
    return [{"q": q.q, "choices": q.choices} for q in questions]


class QuizAnswers(BaseModel):
    learner_id: str | None = None
    answers: list[int] = Field(max_length=20)


@app.post("/api/quiz/{module_id}")
def correct_quiz(module_id: str, body: QuizAnswers, request: Request):
    c = request.app.state.content
    questions = c.quiz.get(module_id)
    if not questions:
        raise HTTPException(404, "Quiz inconnu")
    if len(body.answers) != len(questions):
        raise HTTPException(422, "Répondez à toutes les questions")
    corrections, good = [], 0
    sections = {s.title: s.id for s in c.modules[module_id].sections}
    for q, a in zip(questions, body.answers, strict=True):
        ok = a == q.answer
        good += ok
        corrections.append(
            {
                "correct": ok,
                "answer": q.answer,
                "explanation": q.explanation,
                "section_id": sections.get(q.section),
                "section_title": q.section,
            }
        )
    score = round(100 * good / len(questions))
    lid = _learner(request, body.learner_id)
    if lid:
        request.app.state.store.add_event(lid, "quiz", module_id, score)
    return {"score": score, "good": good, "total": len(questions), "corrections": corrections}


# --- tuteur --------------------------------------------------------------------------------
class TutorIn(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    module_id: str | None = None


@app.post("/api/tutor")
def tutor(body: TutorIn, request: Request):
    _limit(request)
    try:
        result = request.app.state.tutor.ask(body.question.strip(), body.module_id)
    except Exception:  # noqa: BLE001
        log.exception("Erreur du tuteur")
        raise HTTPException(503, "Le tuteur est momentanément indisponible.") from None
    request.app.state.store.record_usage(result.usage)
    out = asdict(result)
    out.pop("usage")
    return out


# --- atelier -------------------------------------------------------------------------------
@app.get("/api/scenarios")
def scenarios(request: Request):
    return [
        {"id": s.id, "title": s.title, "situation": s.situation}
        for s in request.app.state.content.scenarios.values()
    ]


class LabIn(BaseModel):
    scenario_id: str
    prompt: str = Field(max_length=2000)
    learner_id: str | None = None


@app.post("/api/promptlab")
def promptlab(body: LabIn, request: Request):
    scenario = request.app.state.content.scenarios.get(body.scenario_id)
    if not scenario:
        raise HTTPException(404, "Scénario inconnu")
    _limit(request)
    try:
        result = request.app.state.lab.evaluate(scenario, body.prompt)
    except Exception:  # noqa: BLE001
        log.exception("Erreur de l'atelier")
        raise HTTPException(503, "L'évaluation est momentanément indisponible.") from None
    request.app.state.store.record_usage(result.usage)
    lid = _learner(request, body.learner_id)
    if lid and result.status == "ok":
        request.app.state.store.add_event(lid, "promptlab", None, result.score)
    out = asdict(result)
    out.pop("usage")
    return out


# --- tableau de bord -----------------------------------------------------------------------
@app.get("/api/dashboard")
def dashboard(request: Request, source: str = "demo"):
    if source not in {"demo", "reel"}:
        raise HTTPException(422, "source = demo ou reel")
    return request.app.state.store.dashboard(demo=source == "demo")


# --- interface web -------------------------------------------------------------------------
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})
