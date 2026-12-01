import json
import pytest

import config
from agent import graphe
from pipeline import etapes
from pipeline.llm import ReponseLLM

AO_TEST = "26-58568_cap_territoires"
EXIGENCES_JSON = json.dumps({"exigences": [{"id": "E1", "intitule": "Supervision SOC 24/7"}]})


def reponse(texte):
    return ReponseLLM(texte=texte, latence_s=0.1, tokens_entree=10, tokens_sortie=5, modele="faux")


@pytest.fixture
def agent_simule(monkeypatch, tmp_path):
    """LLM qui ne trouve jamais la réponse : la vérification échoue à chaque tour."""
    appels_recherche = []

    def faux_llm(prompt, systeme=None, format_json=False):
        if systeme == etapes.SYSTEME_ANALYSE:
            return reponse(EXIGENCES_JSON)
        return reponse('{"couverture": "aucune", "paragraphes": [], "elements_manquants": "aucun SOC"}')

    def fausse_recherche(question, top_k, **options):
        appels_recherche.append(top_k)
        return [{"id": "x#c0", "texte": "texte", "metadonnees": {"source": "x.md", "page": 0}, "score": 0.5}]

    monkeypatch.setattr(etapes, "appeler_llm", faux_llm)
    monkeypatch.setattr(etapes, "rechercher_chunks", fausse_recherche)
    monkeypatch.setattr(config, "DOSSIER_BROUILLONS", tmp_path)
    monkeypatch.setattr(config, "MAX_ITERATIONS", 2)
    return appels_recherche


def test_la_boucle_s_arrete_et_elargit_la_recherche(agent_simule):
    _, etat = graphe.demarrer(AO_TEST)

    assert etat["iteration"] == 2  # MAX_ITERATIONS atteint, pas de boucle infinie
    assert agent_simule == [config.TOP_K, 2 * config.TOP_K, 3 * config.TOP_K]  # top_k augmente à chaque tour
    assert etat["verification"]["exigences_non_couvertes"] == ["E1"]


def test_pause_puis_reprise_apres_validation(agent_simule, tmp_path):
    thread_id, etat = graphe.demarrer(AO_TEST)
    assert "validation" not in etat  # l'agent attend la décision humaine
    assert (tmp_path / f"{AO_TEST}.md").exists()  # brouillon écrit pour relecture

    etat_final = graphe.valider(thread_id, approuve=True, commentaire="RAS")

    assert etat_final["validation"] == {"statut": "approuvé", "commentaire": "RAS"}
    assert "## Validation humaine" in (tmp_path / f"{AO_TEST}.md").read_text(encoding="utf-8")


def test_valider_un_agent_inconnu():
    with pytest.raises(KeyError):
        graphe.valider("inexistant", approuve=True)
