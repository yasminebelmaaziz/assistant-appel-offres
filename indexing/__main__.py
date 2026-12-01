"""point d'entrée : python -m indexing

le but est de lire la couche gold (data/processed/gold/chunks.parquet) et (ré)indexe tous les chunks dans chroma
ajout : maintenant relancer la commande ne va pas créer de doublons
"""

import logging
import config
from indexing.vector_store import indexer_chunks, ouvrir_collection
from ingestion.couches import lire_gold

logger = logging.getLogger("indexing")


def main() -> None:
    config.configurer_logs()
    if not config.FICHIER_GOLD.exists():
        raise SystemExit("Aucune couche gold : lancer d'abord python -m ingestion")

    chunks = lire_gold(config.FICHIER_GOLD)
    collection = ouvrir_collection(config.DOSSIER_VECTOR_STORE)
    stats = indexer_chunks(collection, chunks)
    logger.info(
        "%d chunks indexés, %d supprimés, %d dans la base", stats["indexes"], stats["supprimes"], stats["total"]
    )


if __name__ == "__main__":
    main()
