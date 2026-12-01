"""Format document propre  : le contrat entre l'ingestion et le reste du projet
"""

from dataclasses import dataclass, field


@dataclass
class Document:
    """morceau de texte lu dans un fichier, avec ses métadonnées

    PDF => un Document correspond à une page (pour pouvoir citer la page)
    Markdown => un Document correspond au fichier entier

    clés attendues dans `metadonnees` =
        source        chemin du fichier, relatif à data/raw
        corpus        "appels_offres" ou "corpus_interne"
        type_document "RC", "CCTP", "reference", "cv", "methodologie"...
        origine       "reconstitué", "fictif" ou "officiel"
        id_ao         identifiant de l'AO (vide pour le corpus interne)
        acheteur      nom de l'acheteur (vide pour le corpus interne)
        date          date au format AAAA-MM-JJ (vide si inconnue)
        page          numéro de page à partir de 1 (0 si sans objet)
    """

    id: str
    texte: str
    metadonnees: dict = field(default_factory=dict)
