from ingestion.chunking import decouper_document, decouper_texte
from ingestion.document import Document
from ingestion.qualite import calculer_rapport


def compter_mots(texte: str) -> int:
    return len(texte.split())


# 10 phrases de 5 mots chacune.
TEXTE = " ".join(f"Phrase numéro {i} assez courte." for i in range(10))


def test_taille_respectee_et_pas_de_chunk_vide():
    chunks = decouper_texte(TEXTE, taille=12, chevauchement=0, compter=compter_mots)
    assert all(0 < compter_mots(c) <= 12 for c in chunks)


def test_tout_le_texte_est_conserve_sans_chevauchement():
    chunks = decouper_texte(TEXTE, taille=12, chevauchement=0, compter=compter_mots)
    assert " ".join(chunks) == TEXTE


def test_chevauchement():
    chunks = decouper_texte(TEXTE, taille=12, chevauchement=5, compter=compter_mots)
    # La dernière phrase d'un chunk est répétée au début du suivant.
    for precedent, suivant in zip(chunks, chunks[1:], strict=False):
        derniere_phrase = " ".join(precedent.split()[-5:])
        assert suivant.startswith(derniere_phrase)


def test_phrase_trop_longue_coupee_entre_deux_mots():
    phrase = " ".join(["mot"] * 30) + "."
    chunks = decouper_texte(phrase, taille=10, chevauchement=0, compter=compter_mots)
    assert len(chunks) == 3
    assert all(compter_mots(c) <= 10 for c in chunks)


def test_chunks_d_un_document():
    document = Document(id="doc.md#p0", texte=TEXTE, metadonnees={"origine": "fictif", "corpus": "corpus_interne"})
    chunks_1 = decouper_document(document, taille=12, chevauchement=5, compter=compter_mots)
    chunks_2 = decouper_document(document, taille=12, chevauchement=5, compter=compter_mots)

    assert [c.id for c in chunks_1] == [c.id for c in chunks_2]  # idempotence
    assert chunks_1[0].id == "doc.md#p0#c0"
    assert chunks_1[1].metadonnees["origine"] == "fictif"  # métadonnées copiées
    assert chunks_1[1].metadonnees["id_document"] == "doc.md#p0"
    assert chunks_1[1].metadonnees["position"] == 1


def test_document_vide_ne_donne_aucun_chunk():
    assert decouper_document(Document(id="vide", texte=""), compter=compter_mots) == []


def test_rapport_qualite():
    meta = {"corpus": "corpus_interne", "source": "a.md", "type_document": "cv", "origine": "fictif", "date": ""}
    documents = [
        Document(id="a", texte="Même texte.", metadonnees=meta),
        Document(id="b", texte="Même texte.", metadonnees={**meta, "source": "b.md"}),
        Document(id="c", texte="", metadonnees={**meta, "source": "c.md"}),
    ]
    chunks = decouper_document(documents[0], taille=50, chevauchement=0, compter=compter_mots)
    echecs = [{"fichier": "d.pdf", "raison": "corrompu"}]

    rapport = calculer_rapport(documents, chunks, echecs)

    assert rapport["fichiers"]["taux_parsing_reussi"] == 0.75  # 3 lus sur 4
    assert rapport["documents"]["vides"] == ["c"]
    assert rapport["documents"]["doublons"] == [["a", "b"]]
    assert rapport["documents"]["metadonnees_manquantes"] == {"date": 3}
    assert len(rapport["alertes"]) == 4
