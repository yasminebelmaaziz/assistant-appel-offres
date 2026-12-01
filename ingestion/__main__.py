"""python -m ingestion

enchaine de la couche bronze (data/raw) aux couches silver et gold :
validation des métadonnées => parsing => nettoyage => chunking => contrôles qualité
Écrit dans data/processed/ :
- silver/documents.parquet : documents nettoyés, métadonnées typées
- gold/chunks.parquet : chunks prêts à indexer
- rapport_qualite.json

"""

import logging
import config
from ingestion.chunking import decouper_documents
from ingestion.couches import ecrire_gold, ecrire_silver
from ingestion.parsing import charger_documents
from ingestion.qualite import calculer_rapport, ecrire_rapport

logger = logging.getLogger("ingestion")


def main() -> None:
    config.configurer_logs()

    documents, echecs = charger_documents(config.DOSSIER_RAW)
    chunks = decouper_documents(documents)
    rapport = calculer_rapport(documents, chunks, echecs)

    ecrire_silver(documents, config.FICHIER_SILVER)
    ecrire_gold(chunks, config.FICHIER_GOLD)
    ecrire_rapport(rapport, config.FICHIER_RAPPORT_QUALITE)

    logger.info(
        "%d fichiers lus, %d en échec %s, %d documents, %d chunks (tokens min/moy/max : %s/%s/%s)",
        rapport["fichiers"]["lus"],
        rapport["fichiers"]["en_echec"],
        rapport["fichiers"]["en_echec_par_etape"] or "(aucun)",
        rapport["documents"]["nombre"],
        rapport["chunks"]["nombre"],
        rapport["chunks"]["tokens_min"],
        rapport["chunks"]["tokens_moyen"],
        rapport["chunks"]["tokens_max"],
    )
    for alerte in rapport["alertes"]:
        logger.warning("Alerte qualité : %s", alerte)
    logger.info("Couche silver : %s", config.FICHIER_SILVER)
    logger.info("Couche gold : %s", config.FICHIER_GOLD)


if __name__ == "__main__":
    main()
