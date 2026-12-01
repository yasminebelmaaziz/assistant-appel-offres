"""ici sont regroupés tous  les paramètres réglables du projet
"""

import logging
import os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

def configurer_logs() -> None:
    """configure la journalisation des scripts (appelée par chaque point d'entrée) """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s : %(message)s")
    
    for bavard in ("httpx", "httpx2", "huggingface_hub", "sentence_transformers", "chromadb"):
        logging.getLogger(bavard).setLevel(logging.WARNING)



#chemins 

RACINE = Path(__file__).resolve().parent

DOSSIER_DATA = RACINE / "data"
DOSSIER_RAW = DOSSIER_DATA / "raw" 
DOSSIER_AO = DOSSIER_RAW / "appels_offres"
DOSSIER_CORPUS = DOSSIER_RAW / "corpus_interne"
DOSSIER_PROCESSED = DOSSIER_DATA / "processed" 
DOSSIER_VECTOR_STORE = DOSSIER_DATA / "vector_store" 

FICHIER_SILVER = DOSSIER_PROCESSED / "silver" / "documents.parquet"  #documents nettoyés +typés
FICHIER_GOLD = DOSSIER_PROCESSED / "gold" / "chunks.parquet"  #chunks prets à indexer
FICHIER_RAPPORT_QUALITE = DOSSIER_PROCESSED / "rapport_qualite.json"
DOSSIER_BROUILLONS = DOSSIER_PROCESSED / "brouillons"  #les rep à relire par un humain

DOSSIER_EVALUATION = RACINE / "evaluation"
FICHIER_QUESTIONS = DOSSIER_EVALUATION / "questions.json"
DOSSIER_RAPPORTS_EVALUATION = DOSSIER_EVALUATION / "rapports"


#chunks
TAILLE_CHUNK = 400
CHEVAUCHEMENT = 50  #choix environ 12% de taille chunk donc ok 


#recherche
TOP_K = 5  #nb chunks renvoyés pour une exigence
MODE_RECHERCHE = "hybride"

NB_CANDIDATS = 20  #chunks pris dans chaque classement avant la fusion
RRF_K = 60  #constante de la fusion par rangs (=> valeur usuelle issue de la littérature)
BM25_K1 = 1.5  #saturation => à partir de combien de répétitions un mot n'apporte presque plus rien
BM25_B = 0.75  #pénalisation chunks longs

MAX_CHUNKS_PAR_DOCUMENT = None

EXCLURE_OBSOLETES = True


#modèles

MODELE_EMBEDDINGS = "intfloat/multilingual-e5-base"
NOM_COLLECTION = "chunks"  # nom de la collection dans la base vectorielle

MODELE_MISTRAL = "mistral-small-latest"

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"

LLM_TEMPERATURE = 0.2  #on la choisit faible car on veut des res stables + fidèles aux sources
LLM_TIMEOUT_S = 60  #délai max d'attente d'une rep
LLM_TENTATIVES = 4  #nb d'essais en cas de quota dépassé/d'erreur serveur
LLM_ATTENTE_S = 2.0  #attente avant un nouvel essai

#prix indicatif pour mistral small pour les analyses de coûts 
PRIX_ENTREE_PAR_MILLION = 0.10
PRIX_SORTIE_PAR_MILLION = 0.30



# pipeline
MAX_EXIGENCES = 10  #nb max d'exigences extraites d'un AO
VERIFIER_FIDELITE_LLM = True  #contrôle par un LLM juge que chaque affirmation est dans les sources
CORPUS_RECHERCHE = "corpus_interne" 

#agent
MAX_ITERATIONS = 2  # nombre maximal de boucles vérification -> recherche (garde-fou anti-boucle)
