"""Stockage SQLite de la progression (pseudonyme) et calcul du tableau de bord d'adoption.

Protection des données : un apprenant n'est identifié que par un UUID aléatoire généré dans
son navigateur, rattaché à une équipe choisie dans une liste fermée. Aucun nom, aucune adresse
IP, aucun texte saisi (questions, demandes) n'est enregistré : seulement des événements
(module terminé, score de quiz, score d'atelier). Les données réelles sont purgées après la
durée de conservation ; les données de démonstration (organisation fictive) sont séparées.
"""

import random
import sqlite3
import threading
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

TEAMS = [
    "Ressources humaines",
    "Finance",
    "Commercial",
    "Service client",
    "Informatique",
    "Formation",
    "Direction",
    "Autre",
]
KINDS = {"module_done", "quiz", "promptlab"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS learners (
    id TEXT PRIMARY KEY, team TEXT NOT NULL, created_at TEXT NOT NULL, demo INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT, learner_id TEXT NOT NULL, kind TEXT NOT NULL,
    module_id TEXT, score REAL, created_at TEXT NOT NULL, demo INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS events_learner ON events (learner_id);
CREATE INDEX IF NOT EXISTS events_demo ON events (demo, kind);
CREATE TABLE IF NOT EXISTS llm_usage (
    day TEXT PRIMARY KEY, calls INTEGER NOT NULL, prompt_tokens INTEGER NOT NULL,
    completion_tokens INTEGER NOT NULL
);
"""


def now() -> datetime:
    return datetime.now(UTC)


def valid_uuid(value: str) -> bool:
    try:
        return str(uuid.UUID(value, version=4)) == value
    except (ValueError, AttributeError, TypeError):
        return False


class Store:
    def __init__(self, path: str | Path, module_ids: list[str]):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.module_ids = module_ids
        self._lock = threading.Lock()
        self._db = sqlite3.connect(self.path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        with self._lock:
            if self.path != ":memory:":
                self._db.execute("PRAGMA journal_mode=WAL")
            self._db.executescript(SCHEMA)

    def _q(self, sql: str, args=()) -> list[sqlite3.Row]:
        with self._lock:
            return self._db.execute(sql, args).fetchall()

    def _w(self, sql: str, args=()) -> None:
        with self._lock, self._db:
            self._db.execute(sql, args)

    # --- apprenants et événements ---------------------------------------------------------
    def register(self, learner_id: str, team: str) -> None:
        self._w(
            "INSERT INTO learners (id, team, created_at, demo) VALUES (?, ?, ?, 0) "
            "ON CONFLICT(id) DO UPDATE SET team = excluded.team WHERE demo = 0",
            (learner_id, team, now().isoformat()),
        )

    def exists(self, learner_id: str) -> bool:
        return bool(self._q("SELECT 1 FROM learners WHERE id = ? AND demo = 0", (learner_id,)))

    def add_event(self, learner_id: str, kind: str, module_id: str | None, score=None) -> None:
        assert kind in KINDS
        self._w(
            "INSERT INTO events (learner_id, kind, module_id, score, created_at, demo) "
            "VALUES (?, ?, ?, ?, ?, 0)",
            (learner_id, kind, module_id, score, now().isoformat()),
        )

    def progress(self, learner_id: str) -> dict:
        rows = self._q(
            "SELECT kind, module_id, MAX(score) AS best, COUNT(*) AS n FROM events "
            "WHERE learner_id = ? AND demo = 0 GROUP BY kind, module_id",
            (learner_id,),
        )
        done = sorted({r["module_id"] for r in rows if r["kind"] == "module_done"})
        quiz = {r["module_id"]: r["best"] for r in rows if r["kind"] == "quiz"}
        lab = [r for r in rows if r["kind"] == "promptlab"]
        return {
            "modules_done": done,
            "quiz_best": quiz,
            "promptlab_best": max((r["best"] for r in lab), default=None),
            "promptlab_attempts": sum(r["n"] for r in lab),
        }

    def purge(self, retention_days: int) -> None:
        cutoff = (now() - timedelta(days=retention_days)).isoformat()
        self._w("DELETE FROM events WHERE demo = 0 AND created_at < ?", (cutoff,))
        self._w(
            "DELETE FROM learners WHERE demo = 0 AND created_at < ? AND id NOT IN "
            "(SELECT learner_id FROM events)",
            (cutoff,),
        )

    # --- coût du modèle ----------------------------------------------------------------
    def record_usage(self, usage: dict) -> None:
        if not usage:
            return
        self._w(
            "INSERT INTO llm_usage VALUES (?, 1, ?, ?) ON CONFLICT(day) DO UPDATE SET "
            "calls = calls + 1, prompt_tokens = prompt_tokens + excluded.prompt_tokens, "
            "completion_tokens = completion_tokens + excluded.completion_tokens",
            (
                now().date().isoformat(),
                usage.get("prompt_tokens", 0),
                usage.get("completion_tokens", 0),
            ),
        )

    # --- tableau de bord ---------------------------------------------------------------
    def dashboard(self, demo: bool) -> dict:
        d = 1 if demo else 0
        learners = self._q("SELECT id, team FROM learners WHERE demo = ?", (d,))
        events = self._q(
            "SELECT learner_id, kind, module_id, score, created_at FROM events WHERE demo = ?",
            (d,),
        )
        team_of = {r["id"]: r["team"] for r in learners}
        week_ago = (now() - timedelta(days=7)).isoformat()

        teams: dict[str, dict] = {}
        for lid, team in team_of.items():
            t = teams.setdefault(
                team,
                {
                    "team": team,
                    "learners": set(),
                    "active": set(),
                    "done": {},
                    "quiz": {},
                    "lab": {},
                },
            )
            t["learners"].add(lid)
        for e in events:
            t = teams.get(team_of.get(e["learner_id"], ""), None)
            if t is None:
                continue
            lid = e["learner_id"]
            if e["created_at"] >= week_ago:
                t["active"].add(lid)
            if e["kind"] == "module_done":
                t["done"].setdefault(e["module_id"], set()).add(lid)
            elif e["kind"] == "quiz":
                key = (lid, e["module_id"])
                t["quiz"][key] = max(t["quiz"].get(key, 0), e["score"] or 0)
            elif e["kind"] == "promptlab":
                t["lab"].setdefault(lid, []).append((e["created_at"], e["score"] or 0))

        rows = []
        for t in sorted(teams.values(), key=lambda x: x["team"]):
            n = len(t["learners"])
            completion = {m: round(100 * len(t["done"].get(m, ())) / n) for m in self.module_ids}
            socle = sum(
                1
                for lid in t["learners"]
                if all(lid in t["done"].get(m, ()) for m in self.module_ids[:3])
            )
            quiz_scores = list(t["quiz"].values())
            firsts = [sorted(v)[0][1] for v in t["lab"].values()]
            bests = [max(s for _, s in v) for v in t["lab"].values()]
            rows.append(
                {
                    "team": t["team"],
                    "learners": n,
                    "active_7d": len(t["active"]),
                    "socle_pct": round(100 * socle / n),
                    "completion": completion,
                    "quiz_avg": round(sum(quiz_scores) / len(quiz_scores)) if quiz_scores else None,
                    "lab_first_avg": round(sum(firsts) / len(firsts)) if firsts else None,
                    "lab_best_avg": round(sum(bests) / len(bests)) if bests else None,
                }
            )

        weeks = []
        start = now() - timedelta(weeks=8)
        for w in range(8):
            lo = (start + timedelta(weeks=w)).isoformat()
            hi = (start + timedelta(weeks=w + 1)).isoformat()
            active = {e["learner_id"] for e in events if lo <= e["created_at"] < hi}
            weeks.append({"week_start": lo[:10], "active_learners": len(active)})

        total = len(team_of)
        return {
            "source": "demo" if demo else "reel",
            "learners": total,
            "active_7d": sum(r["active_7d"] for r in rows),
            "teams": rows,
            "weekly": weeks,
            "module_ids": self.module_ids,
        }

    # --- organisation fictive de démonstration ------------------------------------------
    def seed_demo(self, seed: int = 2026) -> None:
        """(Re)génère l'organisation fictive, datée par rapport à aujourd'hui."""
        rng = random.Random(seed)
        base = now()
        sizes = {
            "Ressources humaines": 14,
            "Finance": 11,
            "Commercial": 18,
            "Service client": 22,
            "Informatique": 16,
            "Formation": 9,
            "Direction": 7,
        }
        # Maturité de départ par équipe : rend les écarts réalistes et lisibles.
        maturity = {
            "Ressources humaines": 0.65,
            "Finance": 0.5,
            "Commercial": 0.45,
            "Service client": 0.7,
            "Informatique": 0.85,
            "Formation": 0.9,
            "Direction": 0.4,
        }
        learners, events = [], []
        for team, size in sizes.items():
            for _ in range(size):
                lid = str(uuid.UUID(int=rng.getrandbits(128), version=4))
                motivation = min(1.0, max(0.05, rng.gauss(maturity[team], 0.2)))
                start_day = rng.randint(5, 56)
                created = base - timedelta(days=start_day, hours=rng.randint(0, 23))
                learners.append((lid, team, created.isoformat()))
                day = 0.0
                for m in self.module_ids:
                    if rng.random() > motivation + 0.15:
                        break
                    day += rng.uniform(0.5, 6)
                    if day >= start_day:
                        break
                    ts = (created + timedelta(days=day)).isoformat()
                    events.append((lid, "module_done", m, None, ts))
                    q = min(100, max(20, rng.gauss(55 + 40 * motivation, 12)))
                    events.append((lid, "quiz", m, round(q / 20) * 20, ts))
                if rng.random() < motivation:
                    first = min(95, max(15, rng.gauss(35 + 25 * motivation, 12)))
                    attempts = rng.randint(1, 4)
                    for a in range(attempts):
                        gain = a * rng.uniform(4, 14)
                        ts = (created + timedelta(days=min(start_day - 0.1, day + a))).isoformat()
                        events.append((lid, "promptlab", None, round(min(100, first + gain)), ts))
        with self._lock, self._db:
            self._db.execute("DELETE FROM events WHERE demo = 1")
            self._db.execute("DELETE FROM learners WHERE demo = 1")
            self._db.executemany(
                "INSERT INTO learners (id, team, created_at, demo) VALUES (?, ?, ?, 1)", learners
            )
            self._db.executemany(
                "INSERT INTO events (learner_id, kind, module_id, score, created_at, demo) "
                "VALUES (?, ?, ?, ?, ?, 1)",
                events,
            )
