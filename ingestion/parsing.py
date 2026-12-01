"""lecture des fichiers bruts (pdf et md) et création des docs"""

import json
import logging
from pathlib import Path
from pydantic import ValidationError
from pypdf import PdfReader
from ingestion.document import Document
from ingestion.nettoyage import nettoyer_texte
from ingestion.schemas import MetadonneesAO, MetadonneesCorpus, erreurs_lisibles

logger = logging.getLogger(__name__)

EXTENSIONS_LUES = (".pdf", ".md")


def lire_pdf(chemin: Path) -> list[str]:
    lecteur = PdfReader(chemin)
    return [page.extract_text() or "" for page in lecteur.pages]


def lire_markdown(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8")


def lire_fichier(chemin: Path) -> list[str]:
    """focntion qui lit un fichier et renvoie une liste de textes (1 page par élément)
    => avec un fichier Markdown = vu comme 1 seule page
    """
    extension = chemin.suffix.lower()
    if extension == ".pdf":
        return lire_pdf(chemin)
    if extension == ".md":
        return [lire_markdown(chemin)]
    raise ValueError(f"Format non pris en charge : {extension}")


def creer_documents(chemin: Path, dossier_raw: Path, metadonnees: dict) -> list[Document]:
    """lit un fichier et crée un doc par page avec ses métadonnées"""
    
    source = chemin.relative_to(dossier_raw).as_posix()
    pages = lire_fichier(chemin)
    est_pdf = chemin.suffix.lower() == ".pdf"

    documents = []

    for numero, texte in enumerate(pages, start=1):
        page = numero if est_pdf else 0
        documents.append(
            Document(
                id=f"{source}#p{page}",
                texte=nettoyer_texte(texte),
                metadonnees={**metadonnees, "source": source, "page": page},
            )
        )
    return documents





def charger_appels_offres(dossier_raw: Path, id_ao: str = "*") -> tuple[list[Document], list[dict]]:
    """Lit les documents des AO décrits par un metadata.json
    => renvoie les documents lus et la liste des échecs (fichier + la raison)
    """

    documents, echecs = [], []
    for fichier_meta in sorted((dossier_raw / "appels_offres").glob(f"{id_ao}/metadata.json")):
        dossier_ao = fichier_meta.parent
        try:
            meta_ao = valider_metadonnees_ao(fichier_meta)
        except ErreurSchema as erreur:
            #métadonnées invalides : l'AO entier est mis de côté, les autres continuent
            logger.warning("Métadonnées invalides, AO ignoré : %s : %s", fichier_meta, erreur)
            echecs.append({"fichier": str(fichier_meta), "etape": "schema", "raison": str(erreur)})
            continue

        for doc in meta_ao.documents:
            chemin = dossier_ao / doc.fichier
            metadonnees = {
                "corpus": "appels_offres",
                "type_document": doc.type,
                "origine": doc.origine,
                "id_ao": meta_ao.identifiant,
                "acheteur": meta_ao.acheteur,
                "date": meta_ao.date_envoi_publication.isoformat(),
                "obsolete": False,
                "remplace_par": "",
            }
            try:
                documents.extend(creer_documents(chemin, dossier_raw, metadonnees))
            except Exception as erreur:
                logger.warning("Lecture impossible de %s : %s", chemin, erreur)
                echecs.append({"fichier": str(chemin), "etape": "lecture", "raison": str(erreur)})
    return documents, echecs


class ErreurSchema(Exception):
    """Les métadonnées d'un fichier ne respectent pas le schéma attendu."""


def lire_json(chemin: Path):
    try:
        return json.loads(chemin.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erreur:
        raise ErreurSchema(f"JSON illisible : {erreur}") from erreur


def valider_metadonnees_ao(fichier_meta: Path) -> MetadonneesAO:
    """Lit et valide le metadata.json d'un AO ; l'identifiant doit être le nom du dossier."""
    try:
        meta = MetadonneesAO.model_validate(lire_json(fichier_meta))
    except ValidationError as erreur:
        raise ErreurSchema(erreurs_lisibles(erreur)) from erreur
    if meta.identifiant != fichier_meta.parent.name:
        raise ErreurSchema(f"identifiant « {meta.identifiant} » différent du dossier « {fichier_meta.parent.name} »")
    return meta


def charger_corpus_interne(dossier_raw: Path) -> tuple[list[Document], list[dict]]:
    """lit les documents du corpus interne fictif
    """
    dossier = dossier_raw / "corpus_interne"
    fichier_meta = dossier / "metadata.json"
    documents, echecs = [], []
    try:
        meta_corpus = lire_json(fichier_meta) if fichier_meta.exists() else {}
    except ErreurSchema as erreur:
        logger.warning("metadata.json du corpus illisible : %s", erreur)
        return [], [{"fichier": str(fichier_meta), "etape": "schema", "raison": str(erreur)}]

    for chemin in sorted(dossier.iterdir()):
        if chemin.suffix.lower() not in EXTENSIONS_LUES:
            continue
        try:
            if chemin.name not in meta_corpus:
                raise ErreurSchema("aucune entrée dans corpus_interne/metadata.json")
            meta = MetadonneesCorpus.model_validate(meta_corpus[chemin.name])
            if meta.remplace_par and meta.remplace_par not in meta_corpus:
                raise ErreurSchema(f"remplace_par désigne un fichier inconnu : {meta.remplace_par}")
        except ValidationError as erreur:
            echecs.append({"fichier": str(chemin), "etape": "schema", "raison": erreurs_lisibles(erreur)})
            logger.warning("Métadonnées invalides, fichier ignoré : %s", chemin)
            continue
        except ErreurSchema as erreur:
            echecs.append({"fichier": str(chemin), "etape": "schema", "raison": str(erreur)})
            logger.warning("Métadonnées absentes, fichier ignoré : %s", chemin)
            continue

        metadonnees = {
            "corpus": "corpus_interne",
            "type_document": meta.type_document,
            "origine": meta.origine,
            "id_ao": "",
            "acheteur": "",
            "date": meta.date.isoformat(),
            "obsolete": meta.remplace_par is not None,
            "remplace_par": meta.remplace_par or "",
        }
        try:
            documents.extend(creer_documents(chemin, dossier_raw, metadonnees))
        except Exception as erreur:
            logger.warning("Lecture impossible de %s : %s", chemin, erreur)
            echecs.append({"fichier": str(chemin), "etape": "lecture", "raison": str(erreur)})
    
    return documents, echecs


def charger_documents(dossier_raw: Path) -> tuple[list[Document], list[dict]]:
    """point d'entrée de l'ingestion : lit les 2 corpus
    => renvoie (documents, echecs) et le reste du projet utilise que cette fonction.
    """

    docs_ao, echecs_ao = charger_appels_offres(dossier_raw)
    docs_interne, echecs_interne = charger_corpus_interne(dossier_raw)

    return docs_ao + docs_interne, echecs_ao + echecs_interne
