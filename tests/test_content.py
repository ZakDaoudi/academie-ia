def test_cinq_modules_avec_sections(content):
    assert list(content.modules) == ["m1", "m2", "m3", "m4", "m5"]
    for m in content.modules.values():
        assert len(m.sections) >= 4
        assert m.objectives
        assert all(s.html.strip() for s in m.sections)


def test_identifiants_de_section_uniques(content):
    ids = [s.id for s in content.sections]
    assert len(ids) == len(set(ids))


def test_quiz_coherent_avec_les_modules(content):
    """Chaque question pointe vers une section existante du module et a une réponse valide."""
    assert set(content.quiz) == set(content.modules)
    for mid, questions in content.quiz.items():
        titles = {s.title for s in content.modules[mid].sections}
        assert len(questions) == 5
        for q in questions:
            assert len(q.choices) == 4
            assert 0 <= q.answer < 4
            assert q.section in titles, f"{mid} : section inconnue « {q.section} »"
            assert q.explanation


def test_bonnes_reponses_reparties(content):
    """Évite un quiz où la bonne réponse serait toujours à la même position."""
    positions = {q.answer for qs in content.quiz.values() for q in qs}
    assert len(positions) >= 3


def test_scenarios(content):
    assert len(content.scenarios) == 4
    for sc in content.scenarios.values():
        assert sc.situation and len(sc.attendus) >= 4
