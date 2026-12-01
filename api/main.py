"""API REST du projet avec FastAPI
rappel pour le lancement : uvicorn api.main:app --reload
"""

from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import config
from agent import graphe
from indexing.recherche import index_bm25_par_defaut, rechercher_chunks
from indexing.vector_store import charger_modele, collection_par_defaut
from pipeline.etapes import AOInconnu, ErreurAnalyse, executer_pipeline
from pipeline.llm import ErreurLLM


@asynccontextmanager
async def demarrage(app: FastAPI): #pour charger le modèle d'embeddings
    config.configurer_logs()
    charger_modele()
    collection_par_defaut()
    index_bm25_par_defaut()
    yield


app = FastAPI(
    title="Assistant de réponse aux appels d'offres",
    description="Recherche dans le corpus interne et rédaction de réponses sourcées.",
    version="0.1.0",
    lifespan=demarrage,
)


#schémas d'entrée et sortie ___________________________ ________________________________


class DemandeRecherche(BaseModel):
    question: str = Field(min_length=3, examples=["Références de tests d'intrusion pour une collectivité"])
    top_k: int = Field(default=config.TOP_K, ge=1, le=20)
    filtres: dict[str, str] = Field(default={"corpus": config.CORPUS_RECHERCHE})
    date_min: str | None = Field(default=None, pattern=r"^\d{4}-\d{2}-\d{2}$", examples=["2023-11-30"])
    mode: Literal["hybride", "vectorielle"] = config.MODE_RECHERCHE


class Resultat(BaseModel):
    id: str
    texte: str
    score: float
    source: str
    page: int
    type_document: str


class ReponseRecherche(BaseModel):
    resultats: list[Resultat]


class DemandeReponse(BaseModel):
    id_ao: str = Field(examples=["26-9502_lacq_orthez_audit_ssi"])


class ReponseAO(BaseModel):
    ao: dict
    exigences: list[dict]
    sections: list[dict]
    verification: dict
    brouillon: str


class ReponseAgent(ReponseAO):
    thread_id: str
    statut: str


class DemandeValidation(BaseModel):
    thread_id: str
    approuve: bool
    commentaire: str = ""


#routes_______________________________________________________________

@app.get("/sante")
def sante() -> dict:
    """Vérifie que le service répond."""
    return {"statut": "ok"}


@app.post("/recherche", response_model=ReponseRecherche)
def recherche(demande: DemandeRecherche) -> ReponseRecherche:
    """cherche à renvoyer les passages du corpus les plus proches de la question, + avec leurs sources"""
    chunks = rechercher_chunks(
        demande.question, top_k=demande.top_k, filtres=demande.filtres, date_min=demande.date_min, mode=demande.mode
    )
    return ReponseRecherche(
        resultats=[
            Resultat(
                id=c["id"],
                texte=c["texte"],
                score=c["score"],
                source=c["metadonnees"].get("source", ""),
                page=c["metadonnees"].get("page", 0),
                type_document=c["metadonnees"].get("type_document", ""),
            )
            for c in chunks
        ]
    )


def traduire_erreur(erreur: Exception) -> HTTPException:
    """Associe chaque erreur métier à un code HTTP clair."""
    if isinstance(erreur, AOInconnu):
        return HTTPException(status_code=404, detail=str(erreur))
    if isinstance(erreur, ErreurLLM):
        return HTTPException(status_code=503, detail=f"LLM indisponible : {erreur}")
    if isinstance(erreur, ErreurAnalyse):
        return HTTPException(status_code=502, detail=str(erreur))
    raise erreur


def vers_reponse(etat: dict) -> dict:
    return {cle: etat[cle] for cle in ("ao", "exigences", "sections", "verification", "brouillon")}


@app.post("/reponse", response_model=ReponseAO)
def reponse(demande: DemandeReponse) -> ReponseAO:
    try:
        etat = executer_pipeline(demande.id_ao)
    except (AOInconnu, ErreurLLM, ErreurAnalyse) as erreur:
        raise traduire_erreur(erreur) from erreur
    return ReponseAO(**vers_reponse(etat))


@app.post("/agent/demarrer", response_model=ReponseAgent)
def agent_demarrer(demande: DemandeReponse) -> ReponseAgent:
    
    try:
        thread_id, etat = graphe.demarrer(demande.id_ao)
    except (AOInconnu, ErreurLLM, ErreurAnalyse) as erreur:
        raise traduire_erreur(erreur) from erreur
    
    return ReponseAgent(thread_id=thread_id, statut="en_attente_de_validation", **vers_reponse(etat))


@app.post("/agent/valider", response_model=ReponseAgent)
def agent_valider(demande: DemandeValidation) -> ReponseAgent:
    try:
        etat = graphe.valider(demande.thread_id, demande.approuve, demande.commentaire)
    except KeyError as erreur:
        raise HTTPException(status_code=404, detail=f"aucun agent en attente pour {demande.thread_id}") from erreur
    
    return ReponseAgent(thread_id=demande.thread_id, statut=etat["validation"]["statut"], **vers_reponse(etat))
