"""pour la recherche lexicale BM25 
=> retrouve les chunks qui contiennent les mots exacts de la question

Pour un mot m de la question et un chunk c :
 idf(m)= log(1 + (N - n(m) +0,5) / (n(m)+0,5))      N chunks , n(m) chunks contenant m
 score(m, c) = idf(m) × f × (k1 + 1) / (f + k1 × (1 - b + b × longueur(c) / longueur_moyenne))
où f est le nombre d'occurrences de m dans c. Le score du chunk est la somme sur les mots.
"""

import math
import re
import unicodedata
from collections import Counter
import config

#les mts trop courants pour aider à distinguer 2 chunks
MOTS_VIDES = set(
    "les des une un le la de du et en au aux pour par sur dans avec est sont qui que quoi son ses leur leurs "
    "ces cette plus pas ou il elle ils nous vous a d l s y ce se".split()
)


def tokeniser(texte: str) -> list[str]:
    sans_accents = unicodedata.normalize("NFKD", texte.lower()).encode("ascii", "ignore").decode()

    return [mot for mot in re.findall(r"\w+", sans_accents) if len(mot) > 1 and mot not in MOTS_VIDES]


class IndexBM25:
    """index BM25 construit en mémoire à partir d'une liste de chunks."""

    def __init__(self, chunks: list[dict]) :
        self.chunks = chunks
        self.mots_par_chunk = [Counter(tokeniser(c["texte"])) for c in chunks]
        self.longueurs = [sum(mots.values()) for mots in self.mots_par_chunk]
        self.longueur_moyenne = sum(self.longueurs) /len(self.longueurs) if chunks else 0.0
        #nb de chunks qui contiennent chaque mot
        self.frequence_documents = Counter(mot for mots in self.mots_par_chunk for mot in mots)


    def idf(self, mot: str) -> float :
        n = self.frequence_documents.get(mot, 0)
        return math.log(1+(len(self.chunks) - n+0.5) / (n+0.5))


    def score(self, mots_question: list[str], indice: int) -> float:
        """score BM25 d'un chunk pour les mots de la question"""
        mots = self.mots_par_chunk[indice]
        normalisation = 1 - config.BM25_B + config.BM25_B * self.longueurs[indice] / (self.longueur_moyenne or 1)
        total = 0.0

        for mot in mots_question:
            f = mots.get(mot, 0)
            if f:
                total+= self.idf(mot) *f *(config.BM25_K1 + 1) / (f + config.BM25_K1 * normalisation)
        return total

    def rechercher(self, question: str, top_k: int, garder=lambda chunk: True) -> list[dict]:
        """permet de renvoyer les `top_k` chunks de meilleur score (score> 0) parmi ceux que `garder` va accepter"""

        mots_question = tokeniser(question)
        resultats = []
        for indice, chunk in enumerate(self.chunks):
            if garder(chunk):
                score = self.score(mots_question, indice)
                if score > 0 :
                    resultats.append({**chunk, "score": round(score, 4)})
        return sorted(resultats, key=lambda r: r["score"], reverse=True)[:top_k]
