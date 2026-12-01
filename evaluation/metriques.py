"""métriques d'évaluation pour recherche et génération"""

from pathlib import PurePosixPath
import config


def documents_distincts(chunks: list[dict]) -> list[str]:
    noms = []
    for chunk in chunks:
        nom = PurePosixPath(chunk["metadonnees"]["source"]).name
        if nom not in noms:
            noms.append(nom)
    return noms


def rappel(attendus: list[str], trouves: list[str]) -> float:
    if not attendus:
        return 0.0
    return len(set(attendus) & set(trouves)) /len(attendus)


def precision(attendus: list[str], trouves: list[str]) -> float:
    if not trouves:
        return 0.0
    return len(set(attendus) & set(trouves)) / len(trouves)


def taux_elements(texte: str, elements: list[str]) -> float:
    """part des elts de réponse attendus présents dans le texte"""
    if not elements :
        return 0.0
    texte = texte.lower()
    return sum(1 for e in elements if e.lower() in texte) / len(elements)


def estimer_cout(tokens_entree: int, tokens_sortie: int) -> float:
    return (tokens_entree * config.PRIX_ENTREE_PAR_MILLION + tokens_sortie * config.PRIX_SORTIE_PAR_MILLION) / 1_000_000


def moyenne(valeurs: list[float]) -> float:
    return round(sum(valeurs) / len(valeurs), 3) if valeurs else 0.0


def mediane(valeurs: list[float]) -> float:
    if not valeurs :
        return 0.0
    tries = sorted(valeurs)
    milieu = len(tries) //2

    return round(tries[milieu] if len(tries) % 2 else (tries[milieu - 1] + tries[milieu]) / 2, 3)
