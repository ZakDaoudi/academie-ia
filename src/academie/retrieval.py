"""Recherche des sections pertinentes pour le tuteur : hybride lexicale (BM25) + sémantique.

Le corpus est petit (quelques dizaines de sections) : l'index tient en mémoire. Les
embeddings des sections sont mis en cache sur disque (clé = empreinte SHA-256 du texte), donc
recalculés uniquement quand le contenu change. Sans accès au modèle d'embeddings, la recherche
reste disponible en mode lexical seul.
"""

import hashlib
import json
import logging
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

import numpy as np

from academie.content import Section

log = logging.getLogger(__name__)

_STOP = set(
    """au aux avec ce ces cet cette dans de des du elle en et eux il ils je la le les leur lui
    ma mais me meme mes moi mon ne nos notre nous on ou par pas pour qu que qui sa se ses son
    sur ta te tes toi ton tu un une vos votre vous est sont etre avoir fait faire peut plus
    tres bien comme quoi quel quelle quels quelles comment pourquoi quand dois doit faut il
    elle cela ca ceci tout tous toute toutes""".split()
)


def normalize(text: str) -> list[str]:
    """Minuscules, sans accents, mots de 3 lettres et plus, racine grossière (6 caractères)."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    words = re.findall(r"[a-z0-9]+", text)
    return [w[:6] for w in words if len(w) >= 3 and w not in _STOP]


class LexicalIndex:
    def __init__(self, sections: list[Section], k1: float = 1.4, b: float = 0.75):
        self.sections = sections
        self.docs = [Counter(normalize(f"{s.title} {s.title} {s.text}")) for s in sections]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lengths) / max(len(self.lengths), 1)
        df = Counter(t for d in self.docs for t in d)
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query: str) -> list[float]:
        terms = normalize(query)
        out = []
        for doc, length in zip(self.docs, self.lengths, strict=True):
            s = 0.0
            for t in terms:
                tf = doc.get(t, 0)
                if tf:
                    denom = tf + self.k1 * (1 - self.b + self.b * length / self.avg)
                    s += self.idf.get(t, 0) * tf * (self.k1 + 1) / denom
            out.append(s)
        return out


class EmbeddingIndex:
    def __init__(self, sections: list[Section], client, model: str, cache_path: Path):
        self.client, self.model = client, model
        texts = [f"{s.module_title} — {s.title}\n{s.text}" for s in sections]
        keys = [hashlib.sha256(t.encode()).hexdigest() for t in texts]
        cache: dict[str, list[float]] = {}
        if cache_path.exists():
            cache = json.loads(cache_path.read_text(encoding="utf-8")).get(model, {})
        missing = [i for i, k in enumerate(keys) if k not in cache]
        if missing:
            resp = client.embeddings.create(model=model, input=[texts[i] for i in missing])
            for i, item in zip(missing, resp.data, strict=True):
                cache[keys[i]] = item.embedding
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps({model: {k: cache[k] for k in keys}}), "utf-8")
            log.info("Embeddings calculés pour %d sections", len(missing))
        matrix = np.array([cache[k] for k in keys], dtype=np.float32)
        self.matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)

    def scores(self, query: str) -> list[float]:
        vec = np.array(
            self.client.embeddings.create(model=self.model, input=[query]).data[0].embedding,
            dtype=np.float32,
        )
        vec /= np.linalg.norm(vec)
        return (self.matrix @ vec).tolist()


def _ranks(scores: list[float]) -> list[int]:
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    ranks = [0] * len(scores)
    for r, i in enumerate(order, start=1):
        ranks[i] = r
    return ranks


class Retriever:
    """Fusion des classements lexical et sémantique (Reciprocal Rank Fusion, k = 60)."""

    def __init__(self, sections: list[Section], embeddings: EmbeddingIndex | None = None):
        self.sections = sections
        self.lexical = LexicalIndex(sections)
        self.embeddings = embeddings

    @property
    def mode(self) -> str:
        return "hybride" if self.embeddings else "lexical"

    def search(self, query: str, k: int = 5, module_id: str | None = None) -> list[Section]:
        lex = self.lexical.scores(query)
        fused = [1 / (60 + r) for r in _ranks(lex)]
        if self.embeddings:
            try:
                sem = self.embeddings.scores(query)
                fused = [f + 1 / (60 + r) for f, r in zip(fused, _ranks(sem), strict=True)]
            except Exception:  # noqa: BLE001 — repli lexical si le service est indisponible
                log.exception("Recherche sémantique indisponible : repli lexical")
        if module_id:  # léger avantage aux sections du module consulté
            fused = [
                f + (0.004 if s.module_id == module_id else 0)
                for f, s in zip(fused, self.sections, strict=True)
            ]
        order = sorted(range(len(fused)), key=lambda i: -fused[i])
        if not self.embeddings:  # en lexical seul, ignorer les sections sans aucun mot commun
            order = [i for i in order if lex[i] > 0]
        return [self.sections[i] for i in order[:k]]
