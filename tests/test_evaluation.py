from evaluation.metriques import documents_distincts, mediane, precision, rappel, taux_elements


def test_mediane_resiste_a_un_pic():
    assert mediane([0.02, 0.03, 31.0]) == 0.03
    assert mediane([1.0, 2.0, 3.0, 4.0]) == 2.5
    assert mediane([]) == 0.0


def chunk(source):
    return {"metadonnees": {"source": source}}


def test_documents_distincts_garde_l_ordre_sans_doublon():
    chunks = [chunk("corpus_interne/b.md"), chunk("corpus_interne/a.md"), chunk("corpus_interne/b.md")]
    assert documents_distincts(chunks) == ["b.md", "a.md"]


def test_rappel_et_precision():
    attendus = ["a.md", "b.md"]
    trouves = ["a.md", "c.md", "d.md", "e.md"]
    assert rappel(attendus, trouves) == 0.5
    assert precision(attendus, trouves) == 0.25


def test_cas_limites():
    assert rappel([], ["a.md"]) == 0.0
    assert precision(["a.md"], []) == 0.0


def test_taux_elements_insensible_a_la_casse():
    assert taux_elements("Qualifié PASSI depuis 2019", ["passi", "ISO 27001"]) == 0.5
