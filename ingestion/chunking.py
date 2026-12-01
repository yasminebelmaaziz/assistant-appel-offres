"""découpage des documents en chunks avant l'indexation
"""

import re
from collections.abc import Callable
from functools import lru_cache
import config
from ingestion.document import Document

#fin de phrase : ., ! ou ? suivi d'espaces ou de retours à la ligne
FIN_DE_PHRASE = re.compile(r"(?<=[.!?])\s+")


@lru_cache(maxsize=1)
def charger_tokenizer():
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(config.MODELE_EMBEDDINGS)


def compter_tokens(texte: str) -> int:
    return len(charger_tokenizer().encode(texte, add_special_tokens=False))


def decouper_en_phrases(texte: str) -> list[str]:
    return [phrase.strip() for phrase in FIN_DE_PHRASE.split(texte) if phrase.strip()]


def couper_phrase_trop_longue(phrase: str, taille: int, compter: Callable[[str], int]) -> list[str]:
    """Coupe entre deux mots une phrase qui dépasse à elle seule la taille d'un chunk"""
    morceaux, mots_courants = [], []
    for mot in phrase.split():
        if mots_courants and compter(" ".join(mots_courants + [mot])) > taille:
            morceaux.append(" ".join(mots_courants))
            mots_courants = []
        mots_courants.append(mot)
    if mots_courants:
        morceaux.append(" ".join(mots_courants))
    return morceaux


def decouper_texte(
    texte: str,
    taille: int,
    chevauchement: int,
    compter: Callable[[str], int],
) -> list[str]:
    """Découpe un texte en chunks d'au plus `taille` tokens, avec chevauchement."""
    
    phrases = []

    for phrase in decouper_en_phrases(texte):
        if compter(phrase) > taille:
            phrases.extend(couper_phrase_trop_longue(phrase, taille, compter))
        else:
            phrases.append(phrase)

    chunks = []
    courant = []  #phrases du chunk en cours de construction
    for phrase in phrases:
        if courant and compter(" ".join(courant + [phrase])) > taille:
            chunks.append(" ".join(courant))
            courant = garder_fin(courant, chevauchement, compter)
            # Si le chevauchement + la phrase dépassent encore, on repart sans chevauchement.
            if courant and compter(" ".join(courant + [phrase])) > taille:
                courant = []
        courant.append(phrase)
    if courant:
        chunks.append(" ".join(courant))
    return chunks


def garder_fin(phrases: list[str], chevauchement: int, compter: Callable[[str], int]) -> list[str]:
    """Renvoie les dernières phrases dont le total ne dépasse pas `chevauchement` tokens."""
    fin = []
    for phrase in reversed(phrases):
        if compter(" ".join([phrase] + fin)) > chevauchement:
            break
        fin.insert(0, phrase)
    return fin


def decouper_document(
    document: Document,
    taille: int | None = None,
    chevauchement: int | None = None,
    compter: Callable[[str], int] = compter_tokens,
) -> list[Document]:
    """découpe un Document en chunks, qui sont eux aussi des Documents.

    Chaque chunk reçoit une copie des métadonnées du document, plus : id_document, position (0, 1, 2...) et nb_tokens
    Son id `<id du document>#c<position>` stable d'une exec à l'autre
    """
    taille = taille or config.TAILLE_CHUNK
    chevauchement = config.CHEVAUCHEMENT if chevauchement is None else chevauchement

    chunks = []
    for position, texte in enumerate(decouper_texte(document.texte, taille, chevauchement, compter)):
        metadonnees = {
            **document.metadonnees,
            "id_document": document.id,
            "position": position,
            "nb_tokens": compter(texte),
        }
        chunks.append(Document(id=f"{document.id}#c{position}", texte=texte, metadonnees=metadonnees))
    return chunks


def decouper_documents(documents: list[Document], **options) -> list[Document]:
    """Découpe une liste de Documents en chunks."""
    chunks = []
    for document in documents:
        chunks.extend(decouper_document(document, **options))
    return chunks
