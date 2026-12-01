import duckdb
import pyarrow.parquet as pq

from ingestion.chunking import decouper_document
from ingestion.couches import SCHEMA_GOLD, SCHEMA_SILVER, ecrire_gold, ecrire_silver, lire_gold
from ingestion.document import Document

META = {
    "source": "corpus_interne/ref.md",
    "corpus": "corpus_interne",
    "type_document": "reference",
    "origine": "fictif",
    "id_ao": "",
    "acheteur": "",
    "date": "2025-06-30",
    "page": 0,
    "obsolete": False,
    "remplace_par": "",
}
DOCUMENTS = [
    Document(id="corpus_interne/ref.md#p0", texte="Audit PASSI. Tests d'intrusion.", metadonnees=META),
    Document(id="corpus_interne/vieux.md#p0", texte="Audit de 2020.", metadonnees={**META, "date": "2020-05-31"}),
]


def compter_mots(texte):
    return len(texte.split())


def chunks_de_test():
    return [c for d in DOCUMENTS for c in decouper_document(d, taille=50, chevauchement=0, compter=compter_mots)]


def test_silver_types_des_colonnes(tmp_path):
    chemin = tmp_path / "silver.parquet"
    ecrire_silver(DOCUMENTS, chemin)

    table = pq.read_table(chemin)
    assert table.schema == SCHEMA_SILVER
    assert str(table.schema.field("date").type) == "date32[day]"  # une vraie date, pas du texte
    assert table.num_rows == 2


def test_gold_aller_retour_identique(tmp_path):
    chemin = tmp_path / "gold.parquet"
    chunks = chunks_de_test()
    ecrire_gold(chunks, chemin)

    relus = lire_gold(chemin)

    assert pq.read_table(chemin).schema == SCHEMA_GOLD
    assert [c["id"] for c in relus] == sorted(c.id for c in chunks)
    premier = next(c for c in relus if c["id"] == chunks[0].id)
    assert premier["metadonnees"] == chunks[0].metadonnees  # dont la date remise en texte


def test_reecriture_identique(tmp_path):
    chemin = tmp_path / "gold.parquet"
    ecrire_gold(chunks_de_test(), chemin)
    premiere = pq.read_table(chemin)
    ecrire_gold(list(reversed(chunks_de_test())), chemin)  # ordre d'entrée différent
    assert pq.read_table(chemin).equals(premiere)  # même contenu : lignes triées par id


def test_requete_duckdb_sur_la_couche_silver(tmp_path):
    chemin = tmp_path / "silver.parquet"
    ecrire_silver(DOCUMENTS, chemin)

    recentes = duckdb.sql(f"SELECT source FROM '{chemin.as_posix()}' WHERE date >= DATE '2023-11-30'").fetchall()

    assert recentes == [("corpus_interne/ref.md",)]
