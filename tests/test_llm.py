import pytest

import config
from pipeline import llm


class FausseReponse:
    def __init__(self, code, donnees=None):
        self.status_code = code
        self._donnees = donnees or {}
        self.text = str(self._donnees)

    def json(self):
        return self._donnees


REPONSE_OK = {
    "model": "mistral-small-latest",
    "choices": [{"message": {"content": "Bonjour"}}],
    "usage": {"prompt_tokens": 12, "completion_tokens": 3},
}


@pytest.fixture(autouse=True)
def config_test(monkeypatch):
    monkeypatch.setattr(config, "MISTRAL_API_KEY", "fausse-cle")
    monkeypatch.setattr(config, "LLM_ATTENTE_S", 0)


def test_reponse_et_mesures(monkeypatch):
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: FausseReponse(200, REPONSE_OK))
    reponse = llm.appeler_llm("Salut", systeme="Sois poli")
    assert reponse.texte == "Bonjour"
    assert (reponse.tokens_entree, reponse.tokens_sortie) == (12, 3)


def test_nouvel_essai_si_quota_depasse(monkeypatch):
    reponses = iter([FausseReponse(429), FausseReponse(200, REPONSE_OK)])
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: next(reponses))
    assert llm.appeler_llm("Salut").texte == "Bonjour"


def test_erreur_apres_tous_les_essais(monkeypatch):
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: FausseReponse(503))
    with pytest.raises(llm.ErreurLLM):
        llm.appeler_llm("Salut")


def test_erreur_immediate_si_cle_refusee(monkeypatch):
    appels = []
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: appels.append(1) or FausseReponse(401))
    with pytest.raises(llm.ErreurLLM):
        llm.appeler_llm("Salut")
    assert len(appels) == 1  # pas de nouvel essai pour une erreur d'authentification


def test_cle_absente(monkeypatch):
    monkeypatch.setattr(config, "MISTRAL_API_KEY", "")
    with pytest.raises(llm.ErreurLLM, match="MISTRAL_API_KEY"):
        llm.appeler_llm("Salut")
