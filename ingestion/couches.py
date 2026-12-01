"""Écriture et lecture des couches silver et gold au format Parquet.

architecture en couches :
- bronze : data/raw/, les fichiers bruts tels quels (PDF, Markdown, metadata.json)
- silver : data/processed/silver/documents.parquet, une ligne par document (page de pdf ou fichier md)
- gold : data/processed/gold/chunks.parquet, une ligne par chunk, prête à être indexée

Pourquoi Parquet plutôt que JSON : format en colonnes, typé (une date reste une date), compressé,
et lisible directement par DuckDB, pandas ou Spark. On peut lire une seule colonne sans charger le reste.

Chaque couche se reconstruit entièrement à partir de la précédente : relancer l'ingestion
réécrit les fichiers à l'identique (même contenu, mêmes identifiants).
"""

from datetime import date
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

from ingestion.document import Document


COLONNES_METADONNEES = [
    ("source", pa.string()),
    ("corpus", pa.string()),
    ("type_document", pa.string()),
    ("origine", pa.string()),
    ("id_ao", pa.string()),
    ("acheteur", pa.string()),
    ("date", pa.date32()),
    ("page", pa.int32()),
    ("obsolete", pa.bool_()),  #remplacé par version + récente
    ("remplace_par", pa.string()),
]

SCHEMA_SILVER = pa.schema([("id", pa.string()), ("texte", pa.string()), *COLONNES_METADONNEES])

SCHEMA_GOLD = pa.schema(
    [
        ("id", pa.string()),
        ("texte", pa.string()),
        *COLONNES_METADONNEES,
        ("id_document", pa.string()),
        ("position", pa.int32()),
        ("nb_tokens", pa.int32()),
    ]
)


def vers_ligne(document: Document, schema: pa.Schema) -> dict:
    """Transforme un Document en ligne de table : une colonne par métadonnée."""
    ligne = {"id": document.id, "texte": document.texte}
    for nom in schema.names[2:]:
        valeur = document.metadonnees.get(nom)
        if nom == "date":
            valeur = date.fromisoformat(valeur) if valeur else None
        ligne[nom] = valeur
    return ligne


def ecrire_couche(documents: list[Document], schema: pa.Schema, chemin: Path) -> None:
    """Écrit des Documents dans un fichier Parquet triés par identifiant."""
    lignes = [vers_ligne(d, schema) for d in sorted(documents, key=lambda d: d.id)]
    chemin.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(lignes, schema=schema), chemin)


def ecrire_silver(documents: list[Document], chemin: Path) -> None:
    ecrire_couche(documents, SCHEMA_SILVER, chemin)


def ecrire_gold(chunks: list[Document], chemin: Path) -> None:
    ecrire_couche(chunks, SCHEMA_GOLD, chemin)


def lire_gold(chemin: Path) -> list[dict]:
    """Lit la couche gold et renvoie les chunks au format {"id", "texte", "metadonnees"}.
    format AAAA-MM-JJ ("" si absente) = format attendu par le reste du projet + Chroma
    """
    chunks = []
    for ligne in pq.read_table(chemin).to_pylist():
        metadonnees = {nom: ligne[nom] for nom in SCHEMA_GOLD.names[2:]}
        metadonnees["date"] = metadonnees["date"].isoformat() if metadonnees["date"] else ""
        chunks.append({"id": ligne["id"], "texte": ligne["texte"], "metadonnees": metadonnees})
    return chunks
