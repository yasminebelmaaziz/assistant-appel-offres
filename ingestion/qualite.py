"""Contrôles de qualité calculés à chaque exécution de l'ingestion."""

import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
import config
from ingestion.document import Document

#métadonnées
CHAMPS_OBLIGATOIRES = {
    "appels_offres": ["source", "type_document", "origine", "id_ao", "acheteur", "date"],
    "corpus_interne": ["source", "type_document", "origine", "date"],
}




def trouver_doublons(documents: list[Document]) -> list[list[str]]:
    """trouve les groupes de documents qui ont exactement le même texte"""
    par_empreinte = defaultdict(list)
    for document in documents:
        if document.texte:
            empreinte = hashlib.sha256(document.texte.encode("utf-8")).hexdigest()
            par_empreinte[empreinte].append(document.id)
    return [ids for ids in par_empreinte.values() if len(ids) > 1]


def compter_metadonnees_manquantes(documents: list[Document]) -> dict[str, int]:
    """Compte pour chaque champ obligatoire le nombre de documents où il est vide.."""
    manquantes = Counter()

    for document in documents:
        corpus = document.metadonnees.get("corpus", "")
        for champ in CHAMPS_OBLIGATOIRES.get(corpus, []):
            if not document.metadonnees.get(champ):
                manquantes[champ]+= 1

    return dict(manquantes)



def calculer_rapport(documents: list[Document], chunks: list[Document], echecs: list[dict]) -> dict:
    """calcule les indicateurs de qualité d'une exécution de l'ingestion"""
    fichiers_lus = {d.metadonnees["source"] for d in documents}
    nb_fichiers = len(fichiers_lus) +len(echecs)
    tokens = [c.metadonnees["nb_tokens"] for c in chunks]

    rapport = {
        "date_execution": datetime.now().isoformat(timespec="seconds"),
        "parametres": {"taille_chunk": config.TAILLE_CHUNK, "chevauchement": config.CHEVAUCHEMENT},
        "fichiers": {
            "lus": len(fichiers_lus),
            "en_echec": len(echecs),
            # "schema" : métadonnées invalides ; "lecture" : fichier illisible (PDF corrompu...).
            "en_echec_par_etape": dict(Counter(e.get("etape", "lecture") for e in echecs)),
            "taux_parsing_reussi": round(len(fichiers_lus) / nb_fichiers, 3) if nb_fichiers else 0.0,
            "echecs": echecs,
        },
        "documents": {
            "nombre": len(documents),
            "par_corpus": dict(Counter(d.metadonnees["corpus"] for d in documents)),
            "vides": [d.id for d in documents if not d.texte],
            "doublons": trouver_doublons(documents),
            "metadonnees_manquantes": compter_metadonnees_manquantes(documents),
            "obsoletes": sorted({d.metadonnees["source"] for d in documents if d.metadonnees.get("obsolete")}), #fichiers remplacés par version + récente, gardés mais exclus de la recher
        },
        "chunks": {
            "nombre": len(chunks),
            "tokens_min": min(tokens, default=0),
            "tokens_moyen": round(sum(tokens) / len(tokens), 1) if tokens else 0,
            "tokens_max": max(tokens, default=0),
            "trop_longs": [c.id for c in chunks if c.metadonnees["nb_tokens"] > config.TAILLE_CHUNK],
        },
    }

    rapport["alertes"] = lister_alertes(rapport)
    return rapport


def lister_alertes(rapport: dict) -> list[str]:
    """traduit les indicateurs anormaux en messages lisibles"""
    alertes = []
    par_etape = rapport["fichiers"]["en_echec_par_etape"]
    if par_etape.get("schema"):
        alertes.append(f"{par_etape['schema']} fichier(s) aux métadonnées invalides, mis de côté")
    if par_etape.get("lecture"):
        alertes.append(f"{par_etape['lecture']} fichier(s) illisible(s)")
    if rapport["documents"]["vides"]:
        alertes.append(f"{len(rapport['documents']['vides'])} document(s) vide(s)")
    if rapport["documents"]["doublons"]:
        alertes.append(f"{len(rapport['documents']['doublons'])} groupe(s) de doublons")
    for champ, nombre in rapport["documents"]["metadonnees_manquantes"].items():
        alertes.append(f"métadonnée '{champ}' manquante pour {nombre} document(s)")
    if rapport["chunks"]["trop_longs"]:
        alertes.append(f"{len(rapport['chunks']['trop_longs'])} chunk(s) plus long(s) que TAILLE_CHUNK")
    return alertes


def ecrire_rapport(rapport: dict, chemin: Path) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")
