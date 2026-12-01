import json

import pytest
from pydantic import ValidationError

import config
from ingestion.parsing import charger_documents
from ingestion.schemas import MetadonneesAO, MetadonneesCorpus, erreurs_lisibles
from tests.test_ingestion import AO_TEST, creer_dossier_raw

META_AO_VALIDE = {
    "identifiant": "26-1_test",
    "titre": "Audit SSI",
    "acheteur": "Commune test",
    "date_envoi_publication": "2026-01-28",
    "date_limite_reponse": "2026-02-18",
    "reference_boamp": "26-9502",
    "cpv": ["72810000"],
    "documents": [{"type": "RC", "fichier": "RC.pdf", "origine": "reconstitué"}],
}


def test_metadonnees_ao_valides():
    meta = MetadonneesAO.model_validate(META_AO_VALIDE)
    assert meta.date_envoi_publication.year == 2026  # la date est convertie en vraie date


@pytest.mark.parametrize(
    "champ, valeur",
    [
        ("date_envoi_publication", "28/01/2026"),  # format de date non ISO
        ("cpv", ["7281"]),  # code CPV trop court
        ("reference_boamp", "abc"),
        ("documents", [{"type": "RC", "fichier": "RC.pdf", "origine": "inventé"}]),  # origine inconnue
        ("titre", ""),
    ],
)
def test_metadonnees_ao_invalides(champ, valeur):
    with pytest.raises(ValidationError):
        MetadonneesAO.model_validate({**META_AO_VALIDE, champ: valeur})


def test_date_limite_avant_publication_refusee():
    with pytest.raises(ValidationError, match="précède"):
        MetadonneesAO.model_validate({**META_AO_VALIDE, "date_limite_reponse": "2025-12-01"})


def test_champ_obligatoire_manquant_et_message_lisible():
    with pytest.raises(ValidationError) as erreur:
        MetadonneesCorpus.model_validate({"type_document": "cv", "date": "2025-01-01"})
    assert erreurs_lisibles(erreur.value) == "origine : Field required"


def test_vrais_metadata_json_du_projet_valides():
    documents, echecs = charger_documents(config.DOSSIER_RAW)
    assert [e for e in echecs if e["etape"] == "schema"] == []
    assert documents


def test_ao_aux_metadonnees_invalides_mis_de_cote(tmp_path):
    raw = creer_dossier_raw(tmp_path)
    fichier = raw / "appels_offres" / AO_TEST / "metadata.json"
    meta = json.loads(fichier.read_text(encoding="utf-8"))
    fichier.write_text(json.dumps({**meta, "date_envoi_publication": "12 juin"}), encoding="utf-8")

    documents, echecs = charger_documents(raw)

    assert len(echecs) == 1
    assert echecs[0]["etape"] == "schema"
    assert "date_envoi_publication" in echecs[0]["raison"]
    assert all(d.metadonnees["corpus"] == "corpus_interne" for d in documents)  # le reste continue


def ajouter_au_corpus(raw, nom, texte, meta):
    (raw / "corpus_interne" / nom).write_text(texte, encoding="utf-8")
    fichier = raw / "corpus_interne" / "metadata.json"
    contenu = json.loads(fichier.read_text(encoding="utf-8"))
    fichier.write_text(json.dumps({**contenu, nom: meta}), encoding="utf-8")


def test_document_remplace_marque_obsolete(tmp_path):
    raw = creer_dossier_raw(tmp_path)
    ancien = {"type_document": "reference", "date": "2020-01-01", "origine": "fictif", "remplace_par": "ref_01.md"}
    ajouter_au_corpus(raw, "ref_ancienne.md", "Ancienne version.", ancien)

    documents, echecs = charger_documents(raw)

    assert echecs == []
    par_source = {d.metadonnees["source"]: d.metadonnees for d in documents}
    assert par_source["corpus_interne/ref_ancienne.md"]["obsolete"] is True
    assert par_source["corpus_interne/ref_ancienne.md"]["remplace_par"] == "ref_01.md"
    assert par_source["corpus_interne/ref_01.md"]["obsolete"] is False


def test_remplace_par_vers_un_fichier_inconnu_refuse(tmp_path):
    raw = creer_dossier_raw(tmp_path)
    meta = {"type_document": "cv", "date": "2022-01-01", "origine": "fictif", "remplace_par": "inexistant.md"}
    ajouter_au_corpus(raw, "cv_ancien.md", "Ancien CV.", meta)

    _, echecs = charger_documents(raw)

    assert len(echecs) == 1
    assert echecs[0]["etape"] == "schema"
    assert "inexistant.md" in echecs[0]["raison"]


def test_fichier_du_corpus_sans_metadonnees_mis_de_cote(tmp_path):
    raw = creer_dossier_raw(tmp_path)
    (raw / "corpus_interne" / "orphelin.md").write_text("Texte sans métadonnées.", encoding="utf-8")

    documents, echecs = charger_documents(raw)

    assert [e["etape"] for e in echecs] == ["schema"]
    assert "orphelin.md" in echecs[0]["fichier"]
    assert not any("orphelin" in d.id for d in documents)
