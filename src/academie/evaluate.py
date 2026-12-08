"""Évaluation de la recherche du tuteur sur un jeu de questions de référence.

Mesure le rappel@k (la section attendue figure dans les k premières) et le MRR.
Sert de barrière de qualité en intégration continue :

    python -m academie.evaluate --min-recall 0.85
"""

import argparse
import json
import sys
from pathlib import Path

from academie.content import load_content
from academie.retrieval import Retriever


def evaluate(retriever: Retriever, questions: list[dict], k: int = 3) -> dict:
    hits, rr, misses = 0, 0.0, []
    for item in questions:
        ids = [s.id for s in retriever.search(item["q"], k=k)]
        if item["section"] in ids:
            hits += 1
            rr += 1 / (ids.index(item["section"]) + 1)
        else:
            misses.append({"q": item["q"], "attendu": item["section"], "obtenu": ids})
    n = len(questions)
    return {"n": n, "k": k, "recall": hits / n, "mrr": rr / n, "misses": misses}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--content", default="content")
    p.add_argument("--questions", default="eval/tutor_questions.json")
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--min-recall", type=float, default=0.0)
    a = p.parse_args()
    content = load_content(a.content)
    questions = json.loads(Path(a.questions).read_text(encoding="utf-8"))
    r = evaluate(Retriever(content.sections), questions, a.k)
    print(
        f"Recherche lexicale — rappel@{r['k']} = {r['recall']:.2f}, "
        f"MRR = {r['mrr']:.2f} (n={r['n']})"
    )
    for m in r["misses"]:
        print(f"  manqué : {m['q']} (attendu {m['attendu']}, obtenu {m['obtenu']})")
    if r["recall"] < a.min_recall:
        print(f"ÉCHEC : rappel inférieur au seuil {a.min_recall}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
