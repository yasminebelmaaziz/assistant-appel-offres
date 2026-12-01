"""agent LangGraph"""

import logging
import uuid
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
import config
from pipeline.etapes import Etat, analyser_ao, ecrire_brouillon, rechercher, rediger, verifier

logger = logging.getLogger(__name__)


class EtatAgent(Etat, total=False):
    validation: dict  #décision humaine : statut + commentaire


def preparer_nouvelle_recherche(etat: EtatAgent) -> dict:
    """cible les exigences en échec et élargit la recherche pour le tour suivant"""
    verification = etat["verification"]
    a_traiter = verification["exigences_non_couvertes"] + verification["exigences_a_revoir"]
    iteration = etat.get("iteration", 0) + 1
    top_k = (etat.get("top_k") or config.TOP_K) + config.TOP_K
    logger.info("Tour %d : nouvelle recherche pour %s avec top_k=%d", iteration, a_traiter, top_k)
    return {"a_traiter": a_traiter, "top_k": top_k, "iteration": iteration}


def choisir_suite(etat: EtatAgent) -> str:
    """après la vérification : nouvelle recherche, ou passage à la validation humaine"""
    if not etat["verification"]["ok"] and etat.get("iteration", 0) < config.MAX_ITERATIONS:
        return "preparer_nouvelle_recherche"
    return "validation_humaine"


def validation_humaine(etat: EtatAgent) -> dict:
    """ écrit le brouillon, puis met l'agent en pause jusqu'à la décision humaine
    """
    ecrire_brouillon(etat)
    decision = interrupt({"brouillon": etat["brouillon"], "verification": etat["verification"]})
    statut = "approuvé" if decision.get("approuve") else "à reprendre"
    return {"validation": {"statut": statut, "commentaire": decision.get("commentaire", "")}}


def finaliser(etat: EtatAgent) -> dict:
    """ ajoute la décision humaine au brouillon et l'écrit"""
    validation = etat["validation"]
    brouillon = (
        etat["brouillon"]
        + f"\n## Validation humaine\n\n- **Statut :** {validation['statut']}\n"
        + f"- **Commentaire :** {validation['commentaire'] or 'aucun'}\n"
    )
    nouvel_etat = {**etat, "brouillon": brouillon}
    ecrire_brouillon(nouvel_etat)
    return {"brouillon": brouillon}


def construire_graphe():
    """déclare les nœuds et les arêtes du graphe puis le compile avec une mémoire"""
    graphe = StateGraph(EtatAgent)
    graphe.add_node("analyser_ao", analyser_ao)
    graphe.add_node("rechercher", rechercher)
    graphe.add_node("rediger", rediger)
    graphe.add_node("verifier", verifier)
    graphe.add_node("preparer_nouvelle_recherche", preparer_nouvelle_recherche)
    graphe.add_node("validation_humaine", validation_humaine)
    graphe.add_node("finaliser", finaliser)

    graphe.add_edge(START, "analyser_ao")
    graphe.add_edge("analyser_ao", "rechercher")
    graphe.add_edge("rechercher", "rediger")
    graphe.add_edge("rediger", "verifier")
    graphe.add_conditional_edges("verifier", choisir_suite, ["preparer_nouvelle_recherche", "validation_humaine"])
    graphe.add_edge("preparer_nouvelle_recherche", "rechercher")
    graphe.add_edge("validation_humaine", "finaliser")
    graphe.add_edge("finaliser", END)


    return graphe.compile(checkpointer=InMemorySaver())


AGENT = construire_graphe()


def demarrer(id_ao: str) -> tuple[str, dict]:

    thread_id = f"{id_ao}-{uuid.uuid4().hex[:8]}"
    reglages = {"configurable": {"thread_id": thread_id}}
    AGENT.invoke({"ao": {"id_ao": id_ao}, "iteration": 0}, reglages)
    
    return thread_id, AGENT.get_state(reglages).values



def valider(thread_id: str, approuve: bool, commentaire: str = "") -> dict:
    reglages = {"configurable": {"thread_id": thread_id}}
    
    if not AGENT.get_state(reglages).next:
        raise KeyError(thread_id)
    AGENT.invoke(Command(resume={"approuve": approuve, "commentaire": commentaire}), reglages)
    return AGENT.get_state(reglages).values


