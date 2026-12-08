import pytest

from academie.pii import detect_pii


@pytest.mark.parametrize(
    "text, kind",
    [
        ("Écris à jean.dupont@exemple.fr pour le relancer", "email"),
        ("Son numéro est le 06 12 34 56 78", "telephone"),
        ("Appelez le +33 6 12 34 56 78", "telephone"),
        ("IBAN FR76 3000 6000 0112 3456 7890 189", "iban"),
        ("NIR : 1 85 05 78 006 084 36", "nir"),
        ("Carte 4111 1111 1111 1111 à débiter", "carte"),
    ],
)
def test_detecte(text, kind):
    assert kind in {m.kind for m in detect_pii(text)}


@pytest.mark.parametrize(
    "text",
    [
        "Rédige un courriel d'excuses pour un retard de trois semaines, 120 mots maximum.",
        "Le budget 2026 est de 45 000 euros pour 12 personnes.",
        "Commande n° 2026-11-0457 livrée le 12/11/2026.",
        "Carte 1234 5678 9012 3456 (numéro factice invalide)",
    ],
)
def test_pas_de_faux_positif(text):
    assert detect_pii(text) == []
