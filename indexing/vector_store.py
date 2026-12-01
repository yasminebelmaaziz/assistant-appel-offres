"""Embeddings et base vectorielle Chroma
"""

import logging
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
import chromadb
from chromadb.config import Settings

import config

logger = logging.getLogger(__name__)

TAILLE_LOT = 32  #nb chunks encodés et enregistrés à la fois


#modèle d'embeddings =======================================


@lru_cache(maxsize=1)
def charger_modele():
    """Charge (une seule fois) le modèle d'embeddings."""
    from sentence_transformers import SentenceTransformer

    logger.info("Chargement du modèle d'embeddings %s", config.MODELE_EMBEDDINGS)
    return SentenceTransformer(config.MODELE_EMBEDDINGS)


def encoder_passages(textes: list[str]) -> list[list[float]]:
    """Calcule les embeddings de textes à indexer (préfixe "passage: ")."""
    vecteurs = charger_modele().encode([f"passage: {t}" for t in textes], normalize_embeddings=True)
    return vecteurs.tolist()


def encoder_question(question: str) -> list[float]:
    """Calcule l'embedding d'une question (préfixe "query: ")."""
    return charger_modele().encode(f"query: {question}", normalize_embeddings=True).tolist()





# base vectorielle ---------------------------------------------------------


def ouvrir_collection(dossier: Path):
    """Ouvre (ou crée) la collection Chroma enregistrée dans `dossier`.

    La distance cosinus est utilisée : elle compare la direction des vecteurs,
    ce qui correspond à la façon dont les embeddings e5 sont entraînés.
    """
    client = chromadb.PersistentClient(path=str(dossier), settings=Settings(anonymized_telemetry=False))
    return client.get_or_create_collection(
        name=config.NOM_COLLECTION,
        configuration={"hnsw": {"space": "cosine"}},
    )


@lru_cache(maxsize=1)
def collection_par_defaut():
    """Collection du projet, ouverte une seule fois (utilisée par le pipeline et l'API)."""
    return ouvrir_collection(config.DOSSIER_VECTOR_STORE)


def date_en_nombre(date: str) -> int:
    """Convertit "2025-06-30" en 20250630 (0 si la date est absente ou mal formée).

    Chroma ne sait comparer (plus grand, plus petit) que des nombres :
    on stocke donc aussi la date sous forme d'entier pour pouvoir filtrer dessus.
    """
    chiffres = date.replace("-", "")
    return int(chiffres) if len(chiffres) == 8 and chiffres.isdigit() else 0


def preparer_metadonnees(metadonnees: dict) -> dict:
    """Ajoute aux métadonnées d'un chunk les champs utiles à la base (date_num)."""
    return {**metadonnees, "date_num": date_en_nombre(metadonnees.get("date", ""))}


def indexer_chunks(
    collection,
    chunks: list[dict],
    encoder: Callable[[list[str]], list[list[float]]] = encoder_passages,
) -> dict:
    """on enregistre les chunks dans la collection, sans créer de doublons.
    """
    ids_nouveaux = {c["id"] for c in chunks}
    ids_existants = set(collection.get(include=[])["ids"])
    ids_obsoletes = sorted(ids_existants - ids_nouveaux)
    if ids_obsoletes:
        collection.delete(ids=ids_obsoletes)

    for debut in range(0, len(chunks), TAILLE_LOT):
        lot = chunks[debut : debut + TAILLE_LOT]
        collection.upsert(
            ids=[c["id"] for c in lot],
            documents=[c["texte"] for c in lot],
            metadatas=[preparer_metadonnees(c["metadonnees"]) for c in lot],
            embeddings=encoder([c["texte"] for c in lot]),
        )
        logger.info("%d / %d chunks indexés", min(debut + TAILLE_LOT, len(chunks)), len(chunks))

    return {"indexes": len(chunks), "supprimes": len(ids_obsoletes), "total": collection.count()}


def construire_filtre(filtres: dict | None, date_min: str | None = None) -> dict | None:
    """Traduit les filtres en clause `where` Chroma.
    """
    conditions = [{cle: valeur} for cle, valeur in (filtres or {}).items()]
    if date_min:
        conditions.append({"date_num": {"$gte": date_en_nombre(date_min)}})
    if not conditions:
        return None
    return conditions[0] if len(conditions) == 1 else {"$and": conditions}


def rechercher_vectoriel(
    question: str,
    top_k: int | None = None,
    filtres: dict | None = None,
    date_min: str | None = None,
    collection=None,
    encoder: Callable[[str], list[float]] = encoder_question,
) -> list[dict]:
    
    """Renvoie les `top_k` chunks les plus proches de la question (recherche par embeddings).
    ici chaque résultat contient : id, texte, metadonnees et score
    (similarité cosinus entre -1 et 1 => + c'est haut + c'est proche)
    + `date_min` écarte les documents plus anciens
    """

    top_k = top_k or config.TOP_K
    collection = collection if collection is not None else collection_par_defaut()
    if collection.count() == 0:
        logger.warning("La base vectorielle est vide : lancer python -m indexing")
        return []

    resultat = collection.query(
        query_embeddings=[encoder(question)],
        n_results=min(top_k, collection.count()),
        where=construire_filtre(filtres, date_min),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"id": id_, "texte": texte, "metadonnees": meta, "score": round(1 - distance, 4)}
        for id_, texte, meta, distance in zip(
            resultat["ids"][0],
            resultat["documents"][0],
            resultat["metadatas"][0],
            resultat["distances"][0],
            strict=True,
        )
    ]
