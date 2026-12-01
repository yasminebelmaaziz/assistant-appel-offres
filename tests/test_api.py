import pytest
from fastapi.testclient import TestClient

from api import main
from pipeline.etapes import AOInconnu
from pipeline.llm import ErreurLLM

client = TestClient(main.app)

ETAT = {
    "ao": {"id_ao": "x"},
    "exigences": [{"id": "E1", "intitule": "y"}],
    "sections": [],
    "verification": {"ok": True},
    "brouillon": "# Brouillon",
}


def test_sante():
    assert client.get("/sante").json() == {"statut": "ok"}


def test_recherche(monkeypatch):
    chunk = {
        "id": "a#c0",
        "texte": "t",
        "score": 0.8,
        "metadonnees": {"source": "a.md", "page": 0, "type_document": "cv"},
    }
    monkeypatch.setattr(main, "rechercher_chunks", lambda question, **options: [chunk])

    reponse = client.post("/recherche", json={"question": "tests d'intrusion"})

    assert reponse.status_code == 200
    assert reponse.json()["resultats"][0]["source"] == "a.md"


def test_recherche_question_trop_courte():
    assert client.post("/recherche", json={"question": "a"}).status_code == 422


def test_reponse(monkeypatch):
    monkeypatch.setattr(main, "executer_pipeline", lambda id_ao: ETAT)
    reponse = client.post("/reponse", json={"id_ao": "x"})
    assert reponse.status_code == 200
    assert reponse.json()["brouillon"] == "# Brouillon"


@pytest.mark.parametrize("erreur, code", [(AOInconnu("AO inconnu"), 404), (ErreurLLM("quota"), 503)])
def test_reponse_erreurs(monkeypatch, erreur, code):
    def echec(id_ao):
        raise erreur

    monkeypatch.setattr(main, "executer_pipeline", echec)
    assert client.post("/reponse", json={"id_ao": "x"}).status_code == code


def test_agent_validation_inconnue():
    reponse = client.post("/agent/valider", json={"thread_id": "inexistant", "approuve": True})
    assert reponse.status_code == 404
