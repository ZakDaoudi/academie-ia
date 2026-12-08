"""Chargement du contenu pédagogique : modules Markdown, banque de quiz, scénarios d'atelier.

Le contenu est rédigé et validé à la main (aucune génération automatique) : c'est la source de
vérité du tuteur, qui ne répond qu'à partir de ces sections.
"""

from dataclasses import dataclass, field
from pathlib import Path

import markdown
import yaml


@dataclass(frozen=True)
class Section:
    id: str  # ex. « m3-s4 »
    module_id: str
    module_title: str
    title: str
    text: str  # Markdown source
    html: str


@dataclass(frozen=True)
class Module:
    id: str
    title: str
    duration: str
    objectives: list[str]
    sections: list[Section]


@dataclass(frozen=True)
class QuizQuestion:
    q: str
    choices: list[str]
    answer: int
    explanation: str
    section: str


@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    situation: str
    attendus: list[str]


@dataclass
class Content:
    modules: dict[str, Module]
    quiz: dict[str, list[QuizQuestion]]
    scenarios: dict[str, Scenario]
    sections: list[Section] = field(default_factory=list)

    def section(self, section_id: str) -> Section | None:
        return next((s for s in self.sections if s.id == section_id), None)


def _split_front_matter(raw: str) -> tuple[dict, str]:
    if not raw.startswith("---"):
        raise ValueError("en-tête YAML manquant")
    _, head, body = raw.split("---", 2)
    return yaml.safe_load(head), body


def _parse_module(path: Path) -> Module:
    meta, body = _split_front_matter(path.read_text(encoding="utf-8"))
    sections: list[Section] = []
    for n, block in enumerate(body.split("\n## ")[1:], start=1):
        title, _, text = block.partition("\n")
        text = text.strip()
        sections.append(
            Section(
                id=f"{meta['id']}-s{n}",
                module_id=meta["id"],
                module_title=meta["title"],
                title=title.strip(),
                text=text,
                html=markdown.markdown(text, extensions=["extra", "sane_lists"]),
            )
        )
    if not sections:
        raise ValueError(f"{path.name} : aucune section « ## »")
    return Module(
        id=meta["id"],
        title=meta["title"],
        duration=str(meta.get("duration", "")),
        objectives=list(meta.get("objectives", [])),
        sections=sections,
    )


def load_content(root: str | Path) -> Content:
    root = Path(root)
    modules = {}
    for path in sorted((root / "modules").glob("*.md")):
        module = _parse_module(path)
        modules[module.id] = module

    raw_quiz = yaml.safe_load((root / "quiz.yaml").read_text(encoding="utf-8"))
    quiz = {mid: [QuizQuestion(**q) for q in questions] for mid, questions in raw_quiz.items()}

    raw_scen = yaml.safe_load((root / "scenarios.yaml").read_text(encoding="utf-8"))
    scenarios = {s["id"]: Scenario(**s) for s in raw_scen}

    sections = [s for m in modules.values() for s in m.sections]
    return Content(modules=modules, quiz=quiz, scenarios=scenarios, sections=sections)
