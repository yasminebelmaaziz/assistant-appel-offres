"""requêtes SQL d'exploration des couches silver et gold avec DuckDB
"""

import logging
import duckdb
import config
logger = logging.getLogger("ingestion.requetes")


REQUETES = {
    "Documents et chunks par corpus et type": """
        SELECT corpus, type_document,
               COUNT(DISTINCT id_document) AS documents,
               COUNT(*) AS chunks,
               ROUND(AVG(nb_tokens)) AS tokens_moyens
        FROM '{gold}'
        GROUP BY corpus, type_document
        ORDER BY corpus, chunks DESC
    """,
    "Références de moins de 3 ans (corpus interne)": """
        SELECT DISTINCT source, date
        FROM '{silver}'
        WHERE type_document = 'reference' AND date >= CURRENT_DATE - INTERVAL 3 YEAR
        ORDER BY date DESC
    """,
    "Références de plus de 3 ans (à ne pas citer pour « moins de 3 ans »)": """
        SELECT DISTINCT source, date
        FROM '{silver}'
        WHERE type_document = 'reference' AND date < CURRENT_DATE - INTERVAL 3 YEAR
        ORDER BY date
    """,
    "Pages et volume par appel d'offres": """
        SELECT id_ao, acheteur, COUNT(*) AS pages, SUM(LENGTH(texte)) AS caracteres
        FROM '{silver}'
        WHERE corpus = 'appels_offres'
        GROUP BY id_ao, acheteur
        ORDER BY id_ao
    """,
    "Chunks les plus longs": """
        SELECT id, nb_tokens
        FROM '{gold}'
        ORDER BY nb_tokens DESC
        LIMIT 5
    """,
}


def executer(requete: str):
    sql = requete.format(
        silver=config.FICHIER_SILVER.as_posix(),
        gold=config.FICHIER_GOLD.as_posix(),
    )
    return duckdb.sql(sql)


def main() -> None:
    config.configurer_logs()
    if not config.FICHIER_GOLD.exists():
        raise SystemExit("Aucune couche gold : lancer d'abord python -m ingestion")
    for titre, requete in REQUETES.items():
        print(f"\n=== {titre}")
        executer(requete).show()


if __name__ == "__main__":
    main()
