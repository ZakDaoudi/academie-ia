"""Détection de données personnelles AVANT tout envoi au modèle de langage.

Mise en pratique du module 3 : si un texte contient une donnée personnelle reconnaissable,
il n'est pas transmis au modèle et l'utilisateur est invité à anonymiser. La détection est
volontairement simple (expressions régulières) : elle illustre le réflexe et protège des cas
courants, sans prétendre à l'exhaustivité.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class PiiMatch:
    kind: str
    label: str


_PATTERNS: list[tuple[str, str, re.Pattern]] = [
    ("email", "adresse e-mail", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    (
        "telephone",
        "numéro de téléphone",
        re.compile(r"(?<!\d)(?:\+33\s?|0033\s?|0)[1-9](?:[\s.-]?\d{2}){4}(?!\d)"),
    ),
    (
        "iban",
        "IBAN",
        re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}(?:\s?[A-Z0-9]{1,3})?\b"),
    ),
    (
        "nir",
        "numéro de sécurité sociale",
        re.compile(
            r"(?<!\d)[12]\s?\d{2}\s?(?:0[1-9]|1[0-2]|[2-9]\d)\s?(?:\d{2}|2[AB])\s?\d{3}\s?\d{3}(?:\s?\d{2})?(?!\d)"
        ),
    ),
    ("carte", "numéro de carte bancaire", re.compile(r"(?<!\d)(?:\d{4}[\s-]?){3}\d{4}(?!\d)")),
]


def _luhn_ok(digits: str) -> bool:
    total, parity = 0, len(digits) % 2
    for i, ch in enumerate(digits):
        d = int(ch)
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def detect_pii(text: str) -> list[PiiMatch]:
    """Renvoie les types de données personnelles détectés (sans les valeurs elles-mêmes)."""
    found: dict[str, PiiMatch] = {}
    for kind, label, pattern in _PATTERNS:
        for m in pattern.finditer(text):
            if kind == "carte" and not _luhn_ok(re.sub(r"\D", "", m.group())):
                continue
            found[kind] = PiiMatch(kind, label)
            break
    return list(found.values())
