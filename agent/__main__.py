""" Lance l'agent, affiche où relire le brouillon, puis demande la validation dans le terminal
python -m agent <id_ao>"""

import logging
import sys
import config
from agent.graphe import demarrer, valider

logger = logging.getLogger("agent")


def main() -> None:
    config.configurer_logs()
    if len(sys.argv) != 2:
        raise SystemExit("Usage : python -m agent <id_ao>")
    id_ao = sys.argv[1]

    thread_id, etat = demarrer(id_ao)
    verification = etat["verification"]
    logger.info(
        "Après %d tour(s) : %d exigences non couvertes, %d à revoir",
        etat.get("iteration", 0),
        len(verification["exigences_non_couvertes"]),
        len(verification["exigences_a_revoir"]),
    )
    logger.info("Brouillon à relire : %s", config.DOSSIER_BROUILLONS / f"{id_ao}.md")

    reponse = input("Approuver le brouillon ? (o/n) ").strip().lower()
    commentaire = input("Commentaire (facultatif) : ").strip()
    etat = valider(thread_id, approuve=reponse == "o", commentaire=commentaire)
    logger.info("Validation enregistrée : %s", etat["validation"]["statut"])


if __name__ == "__main__":
    main()
