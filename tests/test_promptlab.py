from academie.promptlab import CRITERIA, PromptLab, heuristic, total_score

GOOD = (
    "Tu es chargé de clientèle dans une PME de pièces mécaniques. Contexte : la commande du "
    "client a trois semaines de retard à cause de notre fournisseur. Rédige un courriel "
    "d'excuses qui propose une solution, sans promettre de date ferme. Ton professionnel et "
    "empathique, 120 mots maximum. Format : objet puis corps du courriel."
)
BAD = "Fais un mail pour le client en retard."


def test_score_sur_100():
    assert total_score({k: 4 for k in CRITERIA}) == 100
    assert total_score({k: 0 for k in CRITERIA}) == 0
    assert total_score({k: 2 for k in CRITERIA}) == 50


def test_heuristique_ordonne_bonne_et_mauvaise_demande():
    assert total_score(heuristic(GOOD)) > total_score(heuristic(BAD))


def test_evaluation_par_le_juge_bornee(content, fake_chat):
    payload = {
        "criteres": {k: {"note": 9, "commentaire": "ok"} for k in CRITERIA},  # note hors barème
        "points_forts": ["Clair"],
        "conseils": ["Préciser le format"],
        "demande_amelioree": "Tu es…",
    }
    lab = PromptLab(fake_chat(payload), "modele")
    r = lab.evaluate(content.scenarios["mail-retard"], GOOD)
    assert r.status == "ok"
    assert r.score == 100  # notes ramenées à 4
    assert all(c["note"] == 4 for c in r.criteres.values())


def test_donnees_personnelles_bloquees(content, fake_chat):
    client = fake_chat({})
    r = PromptLab(client, "modele").evaluate(
        content.scenarios["mail-retard"], GOOD + " Le client est joignable au 06 12 34 56 78."
    )
    assert r.status == "donnees_personnelles" and client.calls == []


def test_longueur_controlee(content):
    r = PromptLab().evaluate(content.scenarios["mail-retard"], "Trop court")
    assert r.status == "invalide"


def test_mode_heuristique(content):
    r = PromptLab().evaluate(content.scenarios["mail-retard"], GOOD)
    assert r.status == "heuristique" and r.score > 0
