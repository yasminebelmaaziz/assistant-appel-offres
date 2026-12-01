"""nettoyage texte extrait des docs"""

import re

def nettoyer_texte(texte: str) -> str:
    """Rend le texte extrait plus propre, sans en changer le sens.

    - recolle les mots coupés en fin de ligne (« sécu-\\nrité » -> « sécurité »)
    - remplace les espaces insécables et les tabulations par des espaces
    - réduit les espaces multiples à un seul
    - supprime les espaces en début et fin de ligne
    - réduit les lignes vides multiples à une seule
    """
    texte = re.sub(r"(\w)-\n(\w)", r"\1\2", texte)
    texte = texte.replace(" ", " ").replace(" ", " ").replace("\t", " ")
    texte = re.sub(r" {2,}", " ", texte)
    texte = "\n".join(ligne.strip() for ligne in texte.split("\n"))
    texte = re.sub(r"\n{3,}", "\n\n", texte)
    return texte.strip()
