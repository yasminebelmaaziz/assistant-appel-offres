import hashlib
import math

from indexing.vector_store import construire_filtre, indexer_chunks, ouvrir_collection, rechercher_vectoriel

DIMENSION = 64


def faux_vecteur(texte: str) -> list[float]:
    vecteur = [0.0] * DIMENSION
    for mot in texte.lower().split():
        indice = int(hashlib.md5(mot.encode()).hexdigest(), 16) % DIMENSION
        vecteur[indice] += 1.0
    norme = math.sqrt(sum(v * v for v in vecteur)) or 1.0
    return [v / norme for v in vecteur]


def faux_encoder_passages(textes):
    return [faux_vecteur(t) for t in textes]


CHUNKS = [
    {
        "id": "a#c0",
        "texte": "test intrusion portail usagers",
        "metadonnees": {"corpus": "corpus_interne", "type_document": "reference"},
    },
    {
        "id": "b#c0",
        "texte": "registre traitements rgpd dpo",
        "metadonnees": {"corpus": "corpus_interne", "type_document": "reference"},
    },
    {
        "id": "c#c0",
        "texte": "test intrusion exigé par le cctp",
        "metadonnees": {"corpus": "appels_offres", "type_document": "CCTP"},
    },
]


def test_indexation_et_recherche(tmp_path):
    collection = ouvrir_collection(tmp_path)
    indexer_chunks(collection, CHUNKS, encoder=faux_encoder_passages)

    resultats = rechercher_vectoriel("rgpd dpo", top_k=1, collection=collection, encoder=faux_vecteur)
    assert resultats[0]["id"] == "b#c0"
    assert resultats[0]["metadonnees"]["type_document"] == "reference"


def test_filtre_sur_le_corpus(tmp_path):
    collection = ouvrir_collection(tmp_path)
    indexer_chunks(collection, CHUNKS, encoder=faux_encoder_passages)

    resultats = rechercher_vectoriel(
        "test intrusion", top_k=3, filtres={"corpus": "corpus_interne"}, collection=collection, encoder=faux_vecteur
    )
    assert {r["id"] for r in resultats} == {"a#c0", "b#c0"}


def test_reindexation_sans_doublon_et_suppression(tmp_path):
    collection = ouvrir_collection(tmp_path)
    indexer_chunks(collection, CHUNKS, encoder=faux_encoder_passages)
    stats = indexer_chunks(collection, CHUNKS[:2], encoder=faux_encoder_passages)

    assert stats == {"indexes": 2, "supprimes": 1, "total": 2}


def test_construire_filtre():
    assert construire_filtre(None) is None
    assert construire_filtre({"corpus": "x"}) == {"corpus": "x"}
    assert construire_filtre({"corpus": "x", "type_document": "cv"}) == {
        "$and": [{"corpus": "x"}, {"type_document": "cv"}]
    }
