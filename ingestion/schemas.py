"""Schémas des métadonnées brutes (metadata.json), validés avec Pydantic avant l'ingestion.

pourquoi ? parce qu' un metadata.json est écrit à la main ou par un script. 
si un elt est mal renseigné => passerait sans bruit jusqu'à la base vectorielle + fausseraient les filtres

=> un fichier dont les métadonnées sont invalides est mis de côté et signalé dans le rapport qualité
"""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, Field, ValidationError, model_validator

#codes CPV 8 chiffres (nomenclature européenne des marchés publics)
FORMAT_CPV = r"^\d{8}$"


class DocumentAO(BaseModel):
    """Un fichier du dossier de consultation, décrit dans le metadata.json d'un AO."""

    type: Literal["RC", "CCTP", "CCAP", "AE", "BPU", "DQE", "CMT", "autre"]
    fichier: str = Field(min_length=1)
    origine: Literal["reconstitué", "officiel"]



class MetadonneesAO(BaseModel):
    """Contenu attendu du metadata.json d'un appel d'offres."""

    identifiant: str = Field(min_length=1)
    titre: str = Field(min_length=1)
    acheteur: str = Field(min_length=1)
    date_envoi_publication: date
    date_limite_reponse: date | None = None
    reference_boamp: str = Field(pattern=r"^\d{2}-\d+$")
    cpv: list[Annotated[str, Field(pattern=FORMAT_CPV)]] = []
    documents: list[DocumentAO] = []

    @model_validator(mode="after")
    def verifier_dates(self) -> "MetadonneesAO":
        if self.date_limite_reponse and self.date_limite_reponse < self.date_envoi_publication:
            raise ValueError("la date limite de réponse précède la date de publication")
        return self


class MetadonneesCorpus(BaseModel):
    """  métadonnées d'un document du corpus interne"""
    type_document: Literal["presentation", "reference", "cv", "methodologie", "ancienne_reponse"]
    date: date
    origine: Literal["fictif", "officiel"]
    
    remplace_par: str | None = None



def erreurs_lisibles(erreur: ValidationError) -> str:
    """ résume une erreur Pydantic en une ligne : « champ : message ; champ : message »."""
    return " ; ".join(
        f"{'.'.join(str(p) for p in detail['loc']) or 'fichier'} : {detail['msg']}" for detail in erreur.errors()
    )


