from datetime import date

import config
from indexing.lexical import IndexBM25, tokeniser
from indexing.recherche import (
    date_minimale,
    fusionner_par_rangs,
    limiter_par_document,
    rechercher_chunks,
    respecte_filtres,
)
from indexing.vector_store import construire_filtre, date_en_nombre, indexer_chunks, ouvrir_collection
from tests.test_vector_store import faux_encoder_passages, faux_vecteur


def chunk(id_, texte, date="2025-01-01", corpus="corpus_interne", source=None, obsolete=False):
    meta = {"corpus": corpus, "date": date, "source": source or f"{id_}.md", "obsolete": obsolete}
    return {"id": id_, "texte": texte, "metadonnees": meta}


CHUNKS = [
    chunk("recent", "Audit d'architecture et de configuration qualifié PASSI.", date="2025-06-30"),
    chunk("ancien", "Audit de configuration des pare-feux qualifié PASSI.", date="2021-08-31"),
    chunk("rgpd", "Registre des traitements et analyses d'impact RGPD.", date="2025-03-31"),
    chunk("ao", "Le candidat fournit son attestation PASSI.", corpus="appels_offres"),
]


def test_tokeniser_minuscules_sans_accents_ni_mots_vides():
    assert tokeniser("Sécurité des SI et RGPD") == ["securite", "si", "rgpd"]


def test_bm25_favorise_le_mot_rare():
    index = IndexBM25(CHUNKS)
    resultats = index.rechercher("analyses d'impact RGPD", top_k=2)
    assert resultats[0]["id"] == "rgpd"
    assert all(r["score"] > 0 for r in resultats)  # les chunks sans mot commun sont exclus


def test_bm25_respecte_le_filtre():
    index = IndexBM25(CHUNKS)
    resultats = index.rechercher(
        "PASSI", top_k=5, garder=lambda c: respecte_filtres(c, {"corpus": "corpus_interne"}, None)
    )
    assert {r["id"] for r in resultats} == {"recent", "ancien"}


def test_date_minimale():
    assert date_minimale(3, aujourd_hui=date(2026, 11, 30)) == "2023-11-30"
    assert date_minimale(1, aujourd_hui=date(2024, 2, 29)) == "2023-02-28"  # année non bissextile
    assert date_minimale(None) is None


def test_date_en_nombre():
    assert date_en_nombre("2025-06-30") == 20250630
    assert date_en_nombre("") == 0


def test_filtre_chroma_avec_date():
    assert construire_filtre({"corpus": "x"}, date_min="2023-11-30") == {
        "$and": [{"corpus": "x"}, {"date_num": {"$gte": 20231130}}]
    }


def test_fusion_par_rangs():
    a, b, c = {"id": "a"}, {"id": "b"}, {"id": "c"}
    # b est 2e dans les deux classements, a est 1er dans un seul : b passe devant.
    resultat = fusionner_par_rangs([[a, b], [c, b]], top_k=3)
    assert resultat[0]["id"] == "b"
    assert {r["id"] for r in resultat} == {"a", "b", "c"}


def test_recherche_hybride_avec_filtre_de_date(tmp_path):
    collection = ouvrir_collection(tmp_path)
    indexer_chunks(collection, CHUNKS, encoder=faux_encoder_passages)

    sans_date = rechercher_chunks(
        "audit configuration PASSI",
        top_k=5,
        filtres={"corpus": "corpus_interne"},
        mode="hybride",
        collection=collection,
        encoder=faux_vecteur,
    )
    avec_date = rechercher_chunks(
        "audit configuration PASSI",
        top_k=5,
        filtres={"corpus": "corpus_interne"},
        date_min="2023-11-30",
        mode="hybride",
        collection=collection,
        encoder=faux_vecteur,
    )

    assert "ancien" in {r["id"] for r in sans_date}
    assert "ancien" not in {r["id"] for r in avec_date}  # référence de 2021 écartée
    assert avec_date[0]["id"] == "recent"
    assert "ao" not in {r["id"] for r in sans_date}  # filtre de corpus appliqué aux deux recherches


def test_limiter_par_document():
    # Le long mémoire occupe les 4 premières places ; on n'en garde que 2.
    classement = [chunk(f"memoire#c{i}", "x", source="memoire.md") for i in range(4)]
    classement += [chunk("cv", "x"), chunk("ref", "x")]

    resultat = limiter_par_document(classement, top_k=4, max_par_document=2)

    assert [c["id"] for c in resultat] == ["memoire#c0", "memoire#c1", "cv", "ref"]


def test_sans_limite_par_defaut():
    classement = [chunk(f"memoire#c{i}", "x", source="memoire.md") for i in range(4)]
    assert len(limiter_par_document(classement, top_k=3)) == 3  # config : pas de limite


def test_long_document_ne_monopolise_pas_les_resultats(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "MAX_CHUNKS_PAR_DOCUMENT", 2)
    collection = ouvrir_collection(tmp_path)
    long_doc = [chunk(f"long#c{i}", f"audit configuration pare-feux partie {i}", source="long.md") for i in range(6)]
    indexer_chunks(
        collection, long_doc + [chunk("autre", "audit configuration annuaire")], encoder=faux_encoder_passages
    )

    resultat = rechercher_chunks(
        "audit configuration", top_k=3, mode="hybride", collection=collection, encoder=faux_vecteur
    )

    sources = [c["metadonnees"]["source"] for c in resultat]
    assert sources.count("long.md") == 2
    assert "autre.md" in sources


def test_document_obsolete_exclu_par_defaut(tmp_path):
    collection = ouvrir_collection(tmp_path)
    cv = [
        chunk("cv_actuel", "Intervenant B certifications OSCP OSWE", source="cv_02.md"),
        chunk("cv_2022", "Intervenant B certifications OSCP", source="cv_11.md", obsolete=True),
    ]
    indexer_chunks(collection, cv, encoder=faux_encoder_passages)
    options = {"top_k": 5, "mode": "hybride", "collection": collection, "encoder": faux_vecteur}

    par_defaut = rechercher_chunks("certifications Intervenant B", **options)
    historique = rechercher_chunks("certifications Intervenant B", inclure_obsoletes=True, **options)

    assert [c["id"] for c in par_defaut] == ["cv_actuel"]
    assert {c["id"] for c in historique} == {"cv_actuel", "cv_2022"}


def test_mode_inconnu():
    try:
        rechercher_chunks("x", mode="magique", collection=object())
    except ValueError as erreur:
        assert "magique" in str(erreur)
    else:
        raise AssertionError("une ValueError était attendue")
