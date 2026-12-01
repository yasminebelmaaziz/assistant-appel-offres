import json
import shutil
from pathlib import Path

import config
from ingestion.nettoyage import nettoyer_texte
from ingestion.parsing import charger_documents

AO_TEST = "26-58568_cap_territoires"


def creer_dossier_raw(tmp_path: Path) -> Path:
    """Crée un petit data/raw de test : un vrai AO + un fichier du corpus interne."""
    raw = tmp_path / "raw"
    shutil.copytree(config.DOSSIER_AO / AO_TEST, raw / "appels_offres" / AO_TEST)
    interne = raw / "corpus_interne"
    interne.mkdir(parents=True)
    (interne / "ref_01.md").write_text("# Référence\n\nAudit  SSI   d'une mairie.", encoding="utf-8")
    (interne / "metadata.json").write_text(
        json.dumps({"ref_01.md": {"type_document": "reference", "date": "2024-05-01", "origine": "fictif"}}),
        encoding="utf-8",
    )
    return raw


def test_nettoyage():
    texte = "Une sécu-\nrité   renforcée !\n\n\n\nFin  "
    assert nettoyer_texte(texte) == "Une sécurité renforcée !\n\nFin"


def test_lecture_ao_et_corpus(tmp_path):
    documents, echecs = charger_documents(creer_dossier_raw(tmp_path))

    assert echecs == []
    pdf = [d for d in documents if d.metadonnees["corpus"] == "appels_offres"]
    interne = [d for d in documents if d.metadonnees["corpus"] == "corpus_interne"]

    # Un Document par page de PDF, numérotées à partir de 1.
    assert pdf[0].metadonnees["page"] == 1
    assert pdf[0].metadonnees["origine"] == "reconstitué"
    assert pdf[0].metadonnees["id_ao"] == AO_TEST
    assert "Règlement de la consultation" in pdf[0].texte

    # Le Markdown est un seul Document, métadonnées reprises du metadata.json.
    assert len(interne) == 1
    assert interne[0].metadonnees["type_document"] == "reference"
    assert interne[0].metadonnees["origine"] == "fictif"
    assert interne[0].texte == "# Référence\n\nAudit SSI d'une mairie."


def test_identifiants_stables(tmp_path):
    raw = creer_dossier_raw(tmp_path)
    ids_1 = [d.id for d in charger_documents(raw)[0]]
    ids_2 = [d.id for d in charger_documents(raw)[0]]
    assert ids_1 == ids_2
    assert len(ids_1) == len(set(ids_1))  # aucun doublon


def test_pdf_corrompu_ne_bloque_pas(tmp_path):
    raw = creer_dossier_raw(tmp_path)
    (raw / "appels_offres" / AO_TEST / "reconstitue" / "RC.pdf").write_bytes(b"pas un pdf")

    documents, echecs = charger_documents(raw)

    assert len(echecs) == 1
    assert "RC.pdf" in echecs[0]["fichier"]
    assert any(d.metadonnees["type_document"] == "CCTP" for d in documents)
