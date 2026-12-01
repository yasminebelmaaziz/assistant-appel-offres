import json

import pytest

from pipeline import etapes
from pipeline.llm import ReponseLLM

AO_TEST = "26-58568_cap_territoires"

EXIGENCES_JSON = json.dumps(
    {
        "exigences": [
            {"id": "E1", "intitule": "Références de tests d'intrusion", "categorie": "references"},
            {"id": "E2", "intitule": "Supervision SOC 24/7", "categorie": "moyens_humains"},
        ]
    }
)

REDACTION_COMPLETE = json.dumps(
    {
        "couverture": "complete",
        "paragraphes": [
            {"texte": "Le cabinet a réalisé des tests d'intrusion pour un département.", "sources": ["S1"]}
        ],
        "elements_manquants": "",
    }
)

CHUNK = {
    "id": "corpus_interne/ref_02.md#p0#c0",
    "texte": "Tests d'intrusion pour un département.",
    "metadonnees": {
        "source": "corpus_interne/ref_02.md",
        "type_document": "reference",
        "date": "2024-11-30",
        "page": 0,
    },
    "score": 0.9,
}


def reponse(texte: str) -> ReponseLLM:
    return ReponseLLM(texte=texte, latence_s=0.1, tokens_entree=10, tokens_sortie=5, modele="faux")


@pytest.fixture
def faux_services(monkeypatch):
    """Remplace le LLM et la recherche par des fonctions simulées."""

    def faux_llm(prompt, systeme=None, format_json=False):
        if systeme == etapes.SYSTEME_JUGE:
            return reponse('{"paragraphes": [{"numero": 1, "soutenu": true}]}')
        if systeme == etapes.SYSTEME_ANALYSE:
            return reponse(EXIGENCES_JSON)
        if "Supervision" in prompt:
            return reponse('{"couverture": "aucune", "paragraphes": [], "elements_manquants": "aucun SOC"}')
        return reponse(REDACTION_COMPLETE)

    monkeypatch.setattr(etapes, "appeler_llm", faux_llm)
    monkeypatch.setattr(etapes, "rechercher_chunks", lambda question, **options: [CHUNK])


def test_pipeline_complet(faux_services):
    etat = etapes.executer_pipeline(AO_TEST)

    assert [e["id"] for e in etat["exigences"]] == ["E1", "E2"]
    assert etat["ao"]["acheteur"] == "CAP Territoires (60)"
    assert etat["sections"][0]["sources"][0]["ref"] == "S1"
    assert etat["verification"]["exigences_non_couvertes"] == ["E2"]
    assert etat["verification"]["exigences_a_revoir"] == []
    assert etat["verification"]["taux_paragraphes_sources"] == 1.0
    assert "**Non couverte** — E2" in etat["brouillon"]
    assert [j["etape"] for j in etat["journal"]] == ["analyser_ao", "rediger", "rediger", "verifier"]
    # le juge ne contrôle que la section couverte (E1)


def test_ao_inconnu():
    with pytest.raises(etapes.AOInconnu):
        etapes.analyser_ao({"ao": {"id_ao": "n-existe-pas"}})


def test_json_invalide_puis_valide(monkeypatch):
    reponses = iter([reponse("pas du json"), reponse(EXIGENCES_JSON)])
    monkeypatch.setattr(etapes, "appeler_llm", lambda *a, **k: next(reponses))

    etat = etapes.analyser_ao({"ao": {"id_ao": AO_TEST}})
    assert len(etat["exigences"]) == 2
    assert len(etat["journal"]) == 2  # les deux essais sont comptés


def test_json_toujours_invalide(monkeypatch):
    monkeypatch.setattr(etapes, "appeler_llm", lambda *a, **k: reponse("{}"))
    with pytest.raises(etapes.ErreurAnalyse):
        etapes.analyser_ao({"ao": {"id_ao": AO_TEST}})


def test_verification_detecte_citation_inventee_et_paragraphe_sans_source():
    section = {
        "exigence_id": "E1",
        "intitule": "x",
        "texte": "Premier paragraphe [S1][S7].\nSecond paragraphe sans source.",
        "sources": [{"ref": "S1"}],
    }
    resultat = etapes.verifier_section(section)
    assert resultat["citations_invalides"] == ["S7"]
    assert resultat["paragraphes_sans_source"] == 1


def test_paragraphe_point_non_couvert_sans_source_accepte():
    section = {
        "exigence_id": "E1",
        "intitule": "x",
        "texte": "Le cabinet est qualifié PASSI [S1].\n**Point non couvert** : aucune référence ferroviaire.",
        "sources": [{"ref": "S1"}],
    }
    resultat = etapes.verifier_section(section)
    assert resultat["partielle"] is True
    assert resultat["paragraphes_sans_source"] == 0


def test_le_juge_signale_une_affirmation_inventee(faux_services, monkeypatch):
    etat = etapes.executer_pipeline(AO_TEST)

    def juge_strict(prompt, systeme=None, format_json=False):
        return reponse(
            '{"paragraphes": [{"numero": 1, "soutenu": false, "probleme": "maîtrise de la norme IEC 62443"}]}'
        )

    monkeypatch.setattr(etapes, "appeler_llm", juge_strict)
    etat = etapes.verifier(etat)

    assert etat["verification"]["exigences_a_revoir"] == ["E1"]
    assert etat["verification"]["ok"] is False
    assert "IEC 62443" in etat["brouillon"]


def test_le_juge_signale_un_paragraphe_hors_sujet(faux_services, monkeypatch):
    etat = etapes.executer_pipeline(AO_TEST)
    prompts = []

    def juge_pertinence(prompt, systeme=None, format_json=False):
        prompts.append(prompt)
        return reponse(
            '{"paragraphes": [{"numero": 1, "soutenu": true, "pertinent": false,'
            ' "probleme": "audit de sécurité incendie, pas des systèmes d\'information"}]}'
        )

    monkeypatch.setattr(etapes, "appeler_llm", juge_pertinence)
    etat = etapes.verifier(etat)

    assert "Références de tests d'intrusion" in prompts[0]  # le juge reçoit l'exigence
    assert etat["verification"]["exigences_a_revoir"] == ["E1"]
    assert "hors sujet" in etat["verification"]["par_exigence"]["E1"]["affirmations_non_soutenues"][0]


def test_repondre_question(faux_services):
    resultat = etapes.repondre_question("Références de tests d'intrusion")
    assert resultat["section"]["couverture"] == "complete"
    assert resultat["controle"]["citations_invalides"] == []
    assert resultat["chunks"] == [CHUNK]
    assert [j["etape"] for j in resultat["journal"]] == ["rediger", "verifier"]


def test_juge_desactivable(faux_services, monkeypatch):
    monkeypatch.setattr(etapes.config, "VERIFIER_FIDELITE_LLM", False)
    etat = etapes.executer_pipeline(AO_TEST)
    assert "verifier" not in [j["etape"] for j in etat["journal"]]


def test_exigence_sans_document_non_couverte_sans_appel_llm(monkeypatch):
    def llm_interdit(*a, **k):
        raise AssertionError("le LLM ne doit pas être appelé")

    monkeypatch.setattr(etapes, "appeler_llm", llm_interdit)
    section, appels = etapes.rediger_section({"id": "E1", "intitule": "x"}, [])
    assert section["texte"].startswith("NON COUVERT")
    assert appels == []


def test_mise_en_forme_partielle():
    redaction = etapes.Redaction(
        couverture="partielle",
        paragraphes=[etapes.Paragraphe(texte="Qualifié PASSI.", sources=["S1", "S2"])],
        elements_manquants="aucune référence ferroviaire",
    )
    assert etapes.mettre_en_forme(redaction) == (
        "Qualifié PASSI. [S1][S2]\n\nPoint non couvert : aucune référence ferroviaire"
    )


def test_redaction_json_invalide_deux_fois(monkeypatch):
    monkeypatch.setattr(etapes, "appeler_llm", lambda *a, **k: reponse("pas du json"))
    section, appels = etapes.rediger_section({"id": "E1", "intitule": "x"}, [CHUNK])
    assert len(appels) == 2
    assert section["couverture"] == "inconnue"
    assert etapes.verifier_section(section)["paragraphes_sans_source"] == 1  # signalée à revoir


def test_ecrire_brouillon(faux_services, tmp_path):
    etat = etapes.executer_pipeline(AO_TEST)
    chemin = etapes.ecrire_brouillon(etat, dossier=tmp_path)
    assert chemin.name == f"{AO_TEST}.md"
    assert "[S1] corpus_interne/ref_02.md" in chemin.read_text(encoding="utf-8")
