"""
seul point d'accès au LLM du projet

utilisation de mistral small via l'API mistral.
chaque appel = renvoie le texte, la latence et le nb de tokens pour pouvoir mesurer le coût + la vitesse.
"""

import logging
import time
from dataclasses import dataclass
import requests
import config
logger = logging.getLogger(__name__)

#codes HTTP pour lesquels un nouvel essai a du sens : quota dépassé, serveur indisponible
CODES_A_REESSAYER = {429, 500, 502, 503, 504}


class ErreurLLM(Exception):
    """le LLM n'a pas pu répondre"""


@dataclass
class ReponseLLM:
    texte: str
    latence_s: float
    tokens_entree: int
    tokens_sortie: int
    modele: str


def construire_messages(prompt: str, systeme: str | None) -> list[dict]:
    """Construit la liste de messages au format chat."""
    messages = []
    if systeme:
        messages.append({"role": "system", "content": systeme})
    messages.append({"role": "user", "content": prompt})
    return messages


def envoyer_requete(url: str, corps: dict, entetes: dict) -> dict:
    """Envoie la requête, avec de nouveaux essais si le quota est dépassé ou le serveur indisponible."""
    for essai in range(1, config.LLM_TENTATIVES + 1):
        try:
            reponse = requests.post(url, json=corps, headers=entetes, timeout=config.LLM_TIMEOUT_S)
        except requests.RequestException as erreur:
            raison = f"erreur réseau : {erreur}"
        else:
            if reponse.status_code == 200:
                return reponse.json()
            if reponse.status_code not in CODES_A_REESSAYER:
                raise ErreurLLM(f"erreur HTTP {reponse.status_code} : {reponse.text[:200]}")
            raison = f"HTTP {reponse.status_code}"

        if essai < config.LLM_TENTATIVES:
            attente = config.LLM_ATTENTE_S * essai
            logger.warning("Appel LLM échoué (%s), nouvel essai dans %.0f s", raison, attente)
            time.sleep(attente)
    raise ErreurLLM(f"le LLM ne répond pas après {config.LLM_TENTATIVES} essais ({raison})")


def appeler_mistral(messages: list[dict], format_json: bool) -> tuple[str, int, int, str]:
    if not config.MISTRAL_API_KEY:
        raise ErreurLLM("MISTRAL_API_KEY absente : la renseigner dans le fichier .env")
    corps = {"model": config.MODELE_MISTRAL, "messages": messages, "temperature": config.LLM_TEMPERATURE}
    if format_json:
        corps["response_format"] = {"type": "json_object"}
    entetes = {"Authorization": f"Bearer {config.MISTRAL_API_KEY}"}

    donnees = envoyer_requete(config.MISTRAL_URL, corps, entetes)
    usage = donnees.get("usage", {})
    return (
        donnees["choices"][0]["message"]["content"],
        usage.get("prompt_tokens", 0),
        usage.get("completion_tokens", 0),
        donnees.get("model", config.MODELE_MISTRAL),
    )


def appeler_llm(prompt: str, systeme: str | None = None, format_json: bool = False) -> ReponseLLM:
    """envoie un prompt au LLM et renvoie sa réponse
    `format_json=True` demande au LLM une réponse en JSON valide
    """

    messages = construire_messages(prompt, systeme)
    debut = time.perf_counter()

    texte, tokens_entree, tokens_sortie, modele = appeler_mistral(messages, format_json)

    latence = round(time.perf_counter()-debut, 2)
    logger.info("LLM %s : %.2f s, %d tokens en entrée, %d en sortie", modele, latence, tokens_entree, tokens_sortie)
    return ReponseLLM(texte, latence, tokens_entree, tokens_sortie, modele)
