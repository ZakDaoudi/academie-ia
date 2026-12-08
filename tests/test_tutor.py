from academie.retrieval import Retriever, normalize
from academie.tutor import REFUSAL, Tutor


def test_normalisation():
    assert normalize("Les Données personnelles") == ["donnee", "person"]


def test_recherche_lexicale_trouve_la_bonne_section(content):
    r = Retriever(content.sections)
    top = r.search("reconnaissance des émotions au travail interdite", k=3)
    assert any(s.id.startswith("m3") and "AI Act" in s.title for s in top)
    top = r.search("réseau de référents champions", k=2)
    assert top[0].module_id == "m5"


def test_reponse_citee(content, fake_chat):
    client = fake_chat(
        {"answerable": True, "answer": "Non, utilisez l'outil validé.", "citations": [1, 9]}
    )
    tutor = Tutor(Retriever(content.sections), client, "modele")
    r = tutor.ask("Puis-je coller les salaires de l'équipe dans un outil grand public ?")
    assert r.status == "ok"
    assert [s.ref for s in r.sources] == [1]  # la citation 9 (inexistante) est écartée
    assert "Question" in client.calls[0]["messages"][1]["content"]


def test_refus_sans_citation_valide(content, fake_chat):
    client = fake_chat({"answerable": True, "answer": "Réponse inventée", "citations": [42]})
    r = Tutor(Retriever(content.sections), client, "modele").ask(
        "Quelle est la capitale du Pérou ?"
    )
    assert r.status == "refus" and r.answer == REFUSAL


def test_donnees_personnelles_non_envoyees(content, fake_chat):
    client = fake_chat({"answerable": True, "answer": "x", "citations": [1]})
    r = Tutor(Retriever(content.sections), client, "modele").ask(
        "Rédige un mail à marie.martin@exemple.fr sur le RGPD"
    )
    assert r.status == "donnees_personnelles"
    assert client.calls == []


def test_mode_degrade_sans_modele(content):
    r = Tutor(Retriever(content.sections)).ask("Qu'est-ce qu'une hallucination ?")
    assert r.status == "degrade" and r.sources
