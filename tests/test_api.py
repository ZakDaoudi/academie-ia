import uuid

import pytest
from fastapi.testclient import TestClient

from academie.config import get_settings


@pytest.fixture
def client(tmp_path, monkeypatch):
    from tests.conftest import ROOT

    monkeypatch.setenv("CONTENT_DIR", str(ROOT / "content"))
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "")
    monkeypatch.setenv("AZURE_OPENAI_API_KEY", "")
    monkeypatch.setenv("LLM_PER_IP", "3")
    get_settings.cache_clear()
    from academie.api.main import app

    with TestClient(app) as c:
        yield c
    get_settings.cache_clear()


def test_page_et_entetes(client):
    r = client.get("/")
    assert r.status_code == 200 and "Académie" in r.text
    assert "default-src 'self'" in r.headers["content-security-policy"]


def test_modules(client):
    mods = client.get("/api/modules").json()
    assert len(mods) == 5
    m = client.get("/api/modules/m3").json()
    assert "AI Act" in " ".join(s["title"] for s in m["sections"])
    assert client.get("/api/modules/zz").status_code == 404


def test_parcours_complet(client):
    lid = str(uuid.uuid4())
    assert (
        client.post("/api/learners", json={"learner_id": lid, "team": "Finance"}).status_code == 201
    )
    quiz = client.get("/api/quiz/m1").json()
    assert "answer" not in quiz[0]
    r = client.post("/api/quiz/m1", json={"learner_id": lid, "answers": [1, 0, 2, 1, 1]}).json()
    assert r["score"] == 100 and r["corrections"][0]["section_id"] == "m1-s1"
    client.post("/api/progress/module-done", json={"learner_id": lid, "module_id": "m1"})
    client.post("/api/progress/module-done", json={"learner_id": lid, "module_id": "m1"})
    p = client.get(f"/api/progress/{lid}").json()
    assert p["modules_done"] == ["m1"] and p["quiz_best"]["m1"] == 100
    d = client.get("/api/dashboard?source=reel").json()
    assert d["learners"] == 1 and d["teams"][0]["completion"]["m1"] == 100


def test_validation_identifiants(client):
    assert (
        client.post("/api/learners", json={"learner_id": "abc", "team": "Finance"}).status_code
        == 422
    )
    lid = str(uuid.uuid4())
    assert (
        client.post("/api/learners", json={"learner_id": lid, "team": "Pirates"}).status_code == 422
    )
    assert client.get(f"/api/progress/{lid}").status_code == 404


def test_dashboard_demo(client):
    d = client.get("/api/dashboard?source=demo").json()
    assert d["learners"] > 50 and len(d["teams"]) == 7
    assert len(d["weekly"]) == 8
    assert all(0 <= t["socle_pct"] <= 100 for t in d["teams"])


def test_tuteur_degrade_et_limite(client):
    for _ in range(3):
        r = client.post("/api/tutor", json={"question": "Qu'est-ce qu'une hallucination ?"})
        assert r.status_code == 200 and r.json()["status"] == "degrade"
    assert client.post("/api/tutor", json={"question": "encore ?"}).status_code == 429


def test_atelier(client):
    sc = client.get("/api/scenarios").json()[0]["id"]
    r = client.post(
        "/api/promptlab",
        json={"scenario_id": sc, "prompt": "Mail au client, joignable au 06 12 34 56 78"},
    )
    assert r.json()["status"] == "donnees_personnelles"
