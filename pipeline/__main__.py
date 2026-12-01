"""
point d'entrée : python -m pipeline <id_ao>
brouillon écrit dans data/processed/brouillons/<id_ao>.md pour relecture humaine
"""

import logging
import sys
import config
from pipeline.etapes import ecrire_brouillon, executer_pipeline

logger = logging.getLogger("pipeline")


def main() :
    config.configurer_logs()
    if len(sys.argv) != 2 :
        raise SystemExit("usage = python -m pipeline <id_ao>")

    etat = executer_pipeline(sys.argv[1])
    chemin = ecrire_brouillon(etat)

    verification = etat["verification"]
    logger.info(
        "%d exigences, %d non couvertes, %d à revoir, %.0f %% de paragraphes sourcés",
        len(etat["exigences"]),
        len(verification["exigences_non_couvertes"]),
        len(verification["exigences_a_revoir"]),
        100*verification["taux_paragraphes_sources"],
    )
    logger.info("Brouillon à relire : %s", chemin)


if __name__ == "__main__":
    main()