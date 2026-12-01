"""Point d'entrée unique de la recherche : vectorielle seule ou hybride.

ici recherche hybride =
1. on récupère NB_CANDIDATS chunks par la recherche vectorielle (sens) 
2. on récupère NB_CANDIDATS chunks par BM25 (mots exacts) 
3. fusionne les deux classements par rangs (Reciprocal Rank Fusion) : score(chunk)= somme sur les classements de 1/(RRF_K + rang)
   
  => un chunk bien classé dans les deux listes va passer devant

On fusionne les rangs et pas les scores car les deux scores n'ont pas la même échelle
(cosinus entre -1 et 1, nb sans borne pour BM25)

Les mêmes filtres (corpus, type de document, date minimale) s'appliquent aux deux recherches.
"""

import logging
from datetime import date
from functools import lru_cache
import config
from indexing.lexical import IndexBM25
from indexing.vector_store import collection_par_defaut, date_en_nombre, encoder_question, rechercher_vectoriel

logger = logging.getLogger(__name__)


def date_minimale(anciennete_max_ans: int | None, aujourd_hui: date | None = None) -> str | None:
    """Date la plus ancienne acceptée pour « moins de N ans »
    """
    if not anciennete_max_ans:
        return None
    aujourd_hui = aujourd_hui or date.today()
    try:
        limite = aujourd_hui.replace(year=aujourd_hui.year - anciennete_max_ans)
    except ValueError:  # 29 février d'une année non bissextile
        limite = aujourd_hui.replace(year=aujourd_hui.year - anciennete_max_ans, day=28)
    return limite.isoformat()



def construire_index_bm25(collection) -> IndexBM25:
    """construit index BM25 à partir des chunks de la base"""
    contenu = collection.get(include=["documents", "metadatas"])
    chunks = [
        {"id": id_, "texte": texte, "metadonnees": meta}
        for id_, texte, meta in zip(contenu["ids"], contenu["documents"], contenu["metadatas"], strict=True)
    ]
    return IndexBM25(chunks)


@lru_cache(maxsize=1)
def index_bm25_par_defaut() -> IndexBM25:
    """Index BM25 de la base du projet construit 1 fois"""
    return construire_index_bm25(collection_par_defaut())


def respecte_filtres(chunk: dict, filtres: dict | None, date_min: str | None) -> bool:
    """vrai  si le chunk passe les filtres"""
    meta = chunk["metadonnees"]
    if any(meta.get(cle) != valeur for cle, valeur in (filtres or {}).items()):
        return False
    return not date_min or date_en_nombre(meta.get("date", "")) >= date_en_nombre(date_min)


def fusionner_par_rangs(classements: list[list[dict]], top_k: int) -> list[dict]:
    """Reciprocal Rank Fusion (RRF): combine plusieurs classements en un seul"""
    scores, chunks = {}, {}
    for classement in classements:
        for rang, chunk in enumerate(classement, start=1):
            scores[chunk["id"]] = scores.get(chunk["id"], 0.0) + 1 / (config.RRF_K + rang)
            chunks.setdefault(chunk["id"], chunk)
    meilleurs = sorted(scores, key=scores.get, reverse=True)[:top_k]
    return [{**chunks[id_], "score": round(scores[id_], 4)} for id_ in meilleurs]


def limiter_par_document(chunks: list[dict], top_k: int, max_par_document: int | None = None) -> list[dict]:
    """Garde les `top_k` premiers chunks, avec au plus `max_par_document` chunks par fichier source.

    => les chunks doivent être triés du plus pertinent au moins pertinent : on les parcourt dans cet ordre et on saute ceux dont le fichier a déjà atteint son quota.
    Sans limite (None, valeur par défaut de config), on garde simplement les `top_k` premiers.
    """
    max_par_document = max_par_document or config.MAX_CHUNKS_PAR_DOCUMENT
    if not max_par_document:
        return chunks[:top_k]
    gardes, par_document = [], {}
    for chunk in chunks:
        source = chunk["metadonnees"].get("source", chunk["id"])
        if par_document.get(source, 0) < max_par_document:
            gardes.append(chunk)
            par_document[source] = par_document.get(source, 0) + 1
        if len(gardes) == top_k:
            break
    return gardes


def rechercher_chunks(
    question: str,
    top_k: int | None = None,
    filtres: dict | None = None,
    date_min: str | None = None,
    mode: str | None = None,
    collection=None,
    encoder=encoder_question,
    inclure_obsoletes: bool | None = None,
) -> list[dict]:
    """Renvoie les `top_k` chunks les plus pertinents pour la question.

    mode : "vectorielle" ou "hybride" (par défaut : config.MODE_RECHERCHE)
    date_min : "AAAA-MM-JJ", écarte les documents plus anciens.
    inclure_obsoletes : garder les documents remplacés par une version plus récente
    (par défaut : non, voir config.EXCLURE_OBSOLETES).
    Au plus MAX_CHUNKS_PAR_DOCUMENT chunks d'un même fichier sont renvoyés.
    En mode hybride, le score renvoyé est le score de fusion (petit nombre, comparable entre chunks).
    """
    top_k = top_k or config.TOP_K
    mode = mode or config.MODE_RECHERCHE
    if mode not in ("vectorielle", "hybride"):
        raise ValueError(f"mode de recherche inconnu : {mode}")
    if inclure_obsoletes is None:
        inclure_obsoletes = not config.EXCLURE_OBSOLETES
    if not inclure_obsoletes:
        filtres = {**(filtres or {}), "obsolete": False}

    #on prend + de candidats que top_k pour pouvoir ensuite limiter le nombre de chunks par document
    nb_candidats = max(config.NB_CANDIDATS, top_k)
    vectoriel = rechercher_vectoriel(question, nb_candidats, filtres, date_min, collection, encoder)
    
    if mode == "vectorielle":
        return limiter_par_document(vectoriel, top_k)

    index = construire_index_bm25(collection) if collection is not None else index_bm25_par_defaut()
    lexical = index.rechercher(question, nb_candidats, lambda c: respecte_filtres(c, filtres, date_min))
    fusion = fusionner_par_rangs([vectoriel, lexical], top_k=2 * nb_candidats)
    return limiter_par_document(fusion, top_k)
