"""
ce fichier contient les etapes du pipeline de réponse à un appel d'offres

- chaque étape reçoit l'état (dico) + renvoie un nouvel état qui est complété
- utilie parce ce c'est justement le format qui est attendu pour LangGraph (donc les mêmes fonctions servent au pipeline simple +agent)

-analyser_ao => rechercher => rediger => verifier =>(validation humaine)
"""

import json
import logging
import re
from pathlib import Path
from typing import TypedDict
from pydantic import BaseModel, ValidationError
import config
from indexing.recherche import date_minimale, rechercher_chunks
from ingestion.parsing import charger_appels_offres
from pipeline.llm import ReponseLLM, appeler_llm

logger = logging.getLogger(__name__)


CITATION = re.compile(r"\[(S\d+)\]") #citation de source dans le texte rédigé=> [S1], [S2] etc
NON_COUVERT = "NON COUVERT"
PARTIEL = "Point non couvert"


class AOInconnu(Exception):
    """l'id d'AO demandé n'existe pas ou n'a aucun document lisible"""


class ErreurAnalyse(Exception):
    """le LLM n'a pas renvoyé une liste d'exigences valide"""


class Exigence(BaseModel):
    """une exigence extraite du dossier de consultation"""

    id: str
    intitule: str
    categorie: str = "autre"
    critere_evaluation: str = ""
    source: str = ""
    anciennete_max_ans: int | None = None  # ex. 3 pour « références de moins de 3 ans »


class ListeExigences(BaseModel):
    exigences: list[Exigence]


class Etat(TypedDict, total=False):
    """L'état partagé entre les étapes."""

    ao: dict  
    exigences: list[dict]  #sortie de analyser_ao
    documents: dict       #chunks retrouvés
    sections: list[dict]  #1 section rédigée par exigence
    brouillon: str       #en .md
    verification: dict  
    journal: list[dict]  #latence+tokens
    a_traiter: list[str]  # exigences à (re)traiter, vide= toutes
    top_k: int            #nb chunks par exigence
    iteration: int  


#les outils communs

def noter_appel(etat: Etat, etape: str, reponse: ReponseLLM, **infos) -> list[dict]:
    """renvoie le journal complété avec la mesure d'un appel au LLM"""
    entree = {
        "etape": etape,
        "latence_s": reponse.latence_s,
        "tokens_entree": reponse.tokens_entree,
        "tokens_sortie": reponse.tokens_sortie,
        **infos,
    }
    return etat.get("journal", []) + [entree]


def ids_a_traiter(etat: Etat) -> set[str]:
    """ exigences à traiter : celles de `a_traiter` ou toutes si la liste est vide """
    return set(etat.get("a_traiter") or [e["id"] for e in etat["exigences"]])


#analyse de l'ao ---------------------------------------------

SYSTEME_ANALYSE = (
    "Tu es un consultant expert en réponse aux appels d'offres publics. Tu réponds uniquement en JSON valide."
)

PROMPT_ANALYSE = """Voici le dossier de consultation (RC et CCTP) de l'appel d'offres « {titre} » ({acheteur}).

Extrais au plus {nombre} exigences auxquelles le candidat doit répondre dans son offre :
références demandées, qualifications et certifications, moyens humains, méthodologie attendue,
organisation, livrables. Regroupe les exigences proches.

Réponds en JSON avec exactement ce format :
{{"exigences": [{{"id": "E1", "intitule": "...", "categorie": "references | qualifications | moyens_humains | methodologie | organisation | livrables | autre", "critere_evaluation": "critère ou pondération associé, sinon chaîne vide", "source": "RC p.2", "anciennete_max_ans": null}}]}}

Chaque intitulé est une phrase précise, compréhensible sans lire le dossier.
"anciennete_max_ans" : si l'exigence limite l'ancienneté des références (par exemple « au cours des
cinq dernières années »), le nombre d'années (ici 5) ; sinon null.

Dossier :
{dossier}"""


def lire_ao(id_ao: str) -> tuple[dict, str]:
    """ça reenvoie les métadonnées de l'ao + le texte de ses documents, page par page."""
    fichier_meta = config.DOSSIER_AO / id_ao / "metadata.json"
    if not fichier_meta.exists():
        raise AOInconnu(f"AO inconnu : {id_ao}")
    meta = json.loads(fichier_meta.read_text(encoding="utf-8"))

    pages, _ = charger_appels_offres(config.DOSSIER_RAW, id_ao=id_ao)
    if not pages:
        raise AOInconnu(f"l'AO {id_ao} n'a aucun RC ni CCTP lisible")

    dossier = "\n\n".join(f"[{p.metadonnees['type_document']} p.{p.metadonnees['page']}]\n{p.texte}" for p in pages)
    return meta, dossier


def extraire_exigences(prompt: str) -> tuple[list[dict], list[ReponseLLM]]:
    """demande les exigences au LLM et valide le JSON, avec un second essai si besoin"""
    reponses = []
    for essai in (1, 2):
        reponse = appeler_llm(prompt, systeme=SYSTEME_ANALYSE, format_json=True)
        reponses.append(reponse)
        try:
            liste = ListeExigences.model_validate_json(reponse.texte)
            return [e.model_dump() for e in liste.exigences[: config.MAX_EXIGENCES]], reponses
        except ValidationError as erreur:
            logger.warning("JSON des exigences invalide (essai %d) : %s", essai, erreur.errors()[:2])
            prompt += "\n\nTa réponse précédente n'était pas au bon format. Réponds uniquement avec le JSON demandé."
    raise ErreurAnalyse("le LLM n'a pas renvoyé de liste d'exigences valide après 2 essais")


def analyser_ao(etat: Etat) -> Etat:
    """étape 1 : extrait du RC et du CCTP une liste structurée d'exigences."""
    id_ao = etat["ao"]["id_ao"]
    meta, dossier = lire_ao(id_ao)
    prompt = PROMPT_ANALYSE.format(
        titre=meta["titre"], acheteur=meta["acheteur"], nombre=config.MAX_EXIGENCES, dossier=dossier
    )
    exigences, reponses = extraire_exigences(prompt)

    journal = etat.get("journal", [])
    for reponse in reponses:
        journal = noter_appel({"journal": journal}, "analyser_ao", reponse)

    logger.info("%d exigences extraites de l'AO %s", len(exigences), id_ao)
    return {
        **etat,
        "ao": {"id_ao": id_ao, "titre": meta["titre"], "acheteur": meta["acheteur"]},
        "exigences": exigences,
        "journal": journal,
    }


# recherche dans le corpus interne ----------------------------------------


def texte_de_recherche(exigence: dict) -> str:
    """texte envoyé à la recherche vectorielle pour une exigence"""
    return f"{exigence['intitule']} {exigence.get('critere_evaluation', '')}".strip()


def rechercher(etat: Etat) -> Etat:
    """étape 2 : pour chaque exigence, retrouve les chunks pertinents du corpus interne."""
    top_k = etat.get("top_k") or config.TOP_K
    a_traiter = ids_a_traiter(etat)
    documents = dict(etat.get("documents", {}))

    for exigence in etat["exigences"]:
        if exigence["id"] in a_traiter:
            documents[exigence["id"]] = rechercher_chunks(
                texte_de_recherche(exigence),
                top_k=top_k,
                filtres={"corpus": config.CORPUS_RECHERCHE},
                date_min=date_minimale(exigence.get("anciennete_max_ans")),
            )
    return {**etat, "documents": documents}


#rédaction ------------------------------------------------------

SYSTEME_REDACTION = (
    "Tu rédiges des sections de réponses à des appels d'offres pour un cabinet de conseil en cybersécurité. "
    "Tu n'utilises que les sources fournies et tu n'inventes jamais d'information."
)

PROMPT_REDACTION = """Exigence de l'appel d'offres : {intitule}
Critère d'évaluation : {critere}

Sources (extraits du corpus interne du cabinet) :
{sources}

Étape 1 — Couverture. Cherche dans les sources des faits qui répondent DIRECTEMENT à l'exigence,
sur le même objet (par exemple un SOC pour une exigence de SOC, une référence ferroviaire pour une
exigence ferroviaire). Des compétences voisines ne suffisent pas.
Ignore les sources hors sujet, même si leur vocabulaire ressemble à celui de l'exigence : par exemple
« SSI » au sens de sécurité incendie au lieu de sécurité des systèmes d'information, un audit qualité
ISO 9001 au lieu d'ISO 27001, une conformité financière au lieu d'une conformité RGPD ou NIS2.
- "complete" : les sources répondent à toute l'exigence ;
- "partielle" : elles répondent à une partie seulement ;
- "aucune" : elles n'y répondent pas.

Étape 2 — Rédaction, seulement si la couverture n'est pas "aucune" : 1 à 3 paragraphes courts,
avec uniquement des faits écrits dans les sources, sans généralisation ni ajout.
Si deux sources donnent des valeurs différentes pour un même fait (années d'expérience, effectif,
délai...), retiens celle de la source la plus récente (voir « daté du ») et ne cite pas l'ancienne valeur.
Indique pour chaque paragraphe les sources utilisées.

Réponds en JSON avec exactement ce format :
{{"couverture": "complete | partielle | aucune", "paragraphes": [{{"texte": "...", "sources": ["S1"]}}], "elements_manquants": "ce que les sources ne couvrent pas, sinon chaîne vide"}}"""


class Paragraphe(BaseModel):
    texte: str
    sources: list[str] = []


class Redaction(BaseModel):
    """Format JSON attendu du LLM pour la rédaction d'une section."""

    couverture: str
    paragraphes: list[Paragraphe] = []
    elements_manquants: str = ""


def mettre_en_forme(redaction: Redaction) -> str:
    """Transforme la rédaction structurée en texte, citations [S1] en fin de paragraphe."""
    if redaction.couverture.strip().lower() == "aucune" or not redaction.paragraphes:
        return f"{NON_COUVERT} : {redaction.elements_manquants or 'les sources ne répondent pas à cette exigence.'}"
    blocs = [f"{p.texte.strip()} {''.join(f'[{s}]' for s in p.sources)}".strip() for p in redaction.paragraphes]
    if redaction.couverture.strip().lower() == "partielle":
        blocs.append(f"{PARTIEL} : {redaction.elements_manquants or 'à préciser.'}")
    return "\n\n".join(blocs)


def formater_sources(chunks: list[dict]) -> tuple[str, list[dict]]:
    """Numérote les chunks S1, S2... et renvoie le texte pour le prompt et la liste des sources."""
    blocs, sources = [], []
    for numero, chunk in enumerate(chunks, start=1):
        ref = f"S{numero}"
        meta = chunk["metadonnees"]
        blocs.append(
            f"[{ref}] ({meta.get('source')}, {meta.get('type_document')}, daté du {meta.get('date')})\n{chunk['texte']}"
        )
        sources.append(
            {
                "ref": ref,
                "id": chunk["id"],
                "source": meta.get("source"),
                "page": meta.get("page"),
                "score": chunk.get("score"),
            }
        )
    return "\n\n".join(blocs), sources


def rediger_section(exigence: dict, chunks: list[dict]) -> tuple[dict, list[ReponseLLM]]:
    """Rédige la section d'une exigence à partir des seuls chunks fournis.

    Le LLM décide d'abord si les sources couvrent l'exigence, puis rédige.
    Renvoie la section et la liste des appels au LLM (pour le journal).
    """
    section = {"exigence_id": exigence["id"], "intitule": exigence["intitule"], "sources": [], "paragraphes": []}
    if not chunks:
        return {
            **section,
            "couverture": "aucune",
            "texte": f"{NON_COUVERT} : aucun document pertinent trouvé dans le corpus.",
        }, []

    texte_sources, sources = formater_sources(chunks)
    prompt = PROMPT_REDACTION.format(
        intitule=exigence["intitule"],
        critere=exigence.get("critere_evaluation") or "non précisé",
        sources=texte_sources,
    )
    reponses = []
    for essai in (1, 2):
        reponse = appeler_llm(prompt, systeme=SYSTEME_REDACTION, format_json=True)
        reponses.append(reponse)
        try:
            redaction = Redaction.model_validate_json(reponse.texte)
            break
        except ValidationError:
            logger.warning("JSON de rédaction invalide pour %s (essai %d)", exigence["id"], essai)
    else:
        texte = "Réponse du LLM illisible : section à rédiger à la main."
        return {**section, "sources": sources, "couverture": "inconnue", "texte": texte}, reponses

    section = {
        **section,
        "sources": sources,
        "couverture": redaction.couverture.strip().lower(),
        "paragraphes": [p.model_dump() for p in redaction.paragraphes],
        "texte": mettre_en_forme(redaction),
    }
    return section, reponses


def rediger(etat: Etat) -> Etat:
    """Étape 3 : rédige une section par exigence, en citant ses sources."""
    a_traiter = ids_a_traiter(etat)
    anciennes = {s["exigence_id"]: s for s in etat.get("sections", [])}
    journal = etat.get("journal", [])

    sections = []
    for exigence in etat["exigences"]:
        if exigence["id"] in a_traiter or exigence["id"] not in anciennes:
            section, reponses = rediger_section(exigence, etat.get("documents", {}).get(exigence["id"], []))
            for reponse in reponses:
                journal = noter_appel({"journal": journal}, "rediger", reponse, exigence=exigence["id"])
        else:
            section = anciennes[exigence["id"]]
        sections.append(section)

    nouvel_etat = {**etat, "sections": sections, "journal": journal}
    return {**nouvel_etat, "brouillon": assembler_brouillon(nouvel_etat)}


#vérification -----------------------------------------------------------------


def verifier_section(section: dict) -> dict:
    """Contrôles simples, sans LLM : couverte ou non, citations existantes, paragraphes sourcés.

    Le paragraphe « Point non couvert : ... » n'a pas besoin de source :
    il signale justement une absence d'information.
    """
    texte = section["texte"].strip()
    vide = {
        "citations_invalides": [],
        "paragraphes_sans_source": 0,
        "nb_paragraphes": 0,
        "affirmations_non_soutenues": [],
    }
    if texte.upper().startswith(NON_COUVERT):
        return {"couverte": False, "partielle": False, **vide}

    refs_fournies = {s["ref"] for s in section["sources"]}
    paragraphes = [p.strip() for p in texte.split("\n") if p.strip() and not p.strip().startswith("#")]
    partiels = [p for p in paragraphes if p.lstrip("*_ ").lower().startswith(PARTIEL.lower())]
    a_sourcer = [p for p in paragraphes if p not in partiels]
    return {
        **vide,
        "couverte": True,
        "partielle": bool(partiels),
        "citations_invalides": sorted({c for c in CITATION.findall(texte) if c not in refs_fournies}),
        "paragraphes_sans_source": sum(1 for p in a_sourcer if not CITATION.search(p)),
        "nb_paragraphes": len(a_sourcer),
    }


class AvisParagraphe(BaseModel):
    numero: int
    soutenu: bool  #fidélité= ce qui est écrit est-il dans les sources ?
    pertinent: bool = True  #pertinence = le paragraphe traite-t-il bien l'objet de l'exigence ?
    probleme: str = ""


class JugementFidelite(BaseModel):
    paragraphes: list[AvisParagraphe] = []


SYSTEME_JUGE = (
    "Tu contrôles des paragraphes de réponse à un appel d'offres : fidélité aux sources et pertinence "
    "par rapport à l'exigence. Tu réponds uniquement en JSON."
)

PROMPT_JUGE = """Exigence de l'appel d'offres : {exigence}

Sources :
{sources}

Paragraphes à contrôler :
{paragraphes}

Pour chaque paragraphe, donne deux avis.

1. "soutenu" (fidélité aux sources) :
- vrai : chaque fait du paragraphe est écrit dans les sources, éventuellement reformulé ou résumé ;
- faux : le paragraphe contient au moins un fait absent des sources ou qui les contredit
  (certification, norme, référence, compétence, domaine d'intervention), ou étend une information
  à un domaine que les sources ne mentionnent pas.
Vérifie chaque nombre AVEC son unité : une durée, un montant, un effectif ou une date doivent
correspondre exactement à la source (une durée exprimée en euros est une erreur).

2. "pertinent" (pertinence par rapport à l'exigence) :
- vrai : le paragraphe traite le même objet que l'exigence ;
- faux : il s'appuie sur une prestation d'un autre domaine, même si le vocabulaire se ressemble
  (par exemple un audit de sécurité incendie « SSI » pour une exigence de sécurité des systèmes
  d'information, un audit qualité ISO 9001 pour une exigence ISO 27001).

Les phrases de liaison sans fait précis ne comptent pas.

Réponds en JSON : {{"paragraphes": [{{"numero": 1, "soutenu": true, "pertinent": true, "probleme": "problème constaté, sinon chaîne vide"}}]}}"""


def juger_fidelite(section: dict, chunks: list[dict]) -> tuple[list[str], ReponseLLM | None]:
    """Demande à un LLM juge, paragraphe par paragraphe, si le texte est fidèle aux sources
    et pertinent pour l'exigence.
    Renvoie la liste des problèmes trouvés (vide si tout va bien).
    """
    
    if not section.get("paragraphes"):
        return [], None
    texte_sources, _ = formater_sources(chunks)
    texte_paragraphes = "\n\n".join(f"{n}. {p['texte']}" for n, p in enumerate(section["paragraphes"], start=1))
    prompt = PROMPT_JUGE.format(exigence=section["intitule"], sources=texte_sources, paragraphes=texte_paragraphes)
    reponse = appeler_llm(prompt, systeme=SYSTEME_JUGE, format_json=True)
    try:
        jugement = JugementFidelite.model_validate_json(reponse.texte)
    except ValidationError:
        logger.warning("Réponse du juge illisible pour %s", section["exigence_id"])
        return ["contrôle de fidélité impossible (réponse du juge illisible)"], reponse

    problemes = []
    for avis in jugement.paragraphes:
        if not avis.pertinent:
            problemes.append(f"paragraphe {avis.numero} hors sujet : {avis.probleme or "source d'un autre domaine"}")
        elif not avis.soutenu:
            problemes.append(f"paragraphe {avis.numero} : {avis.probleme or 'non soutenu'}")
    return problemes, reponse


def verifier(etat: Etat) -> Etat:
    """étape 4= vérifie chaque section et liste les exigences non couvertes ou à revoir.

    1. contrôles simples (citations présentes et existantes)
    2. si VERIFIER_FIDELITE_LLM : un LLM juge cherche les affirmations absentes des sources
    """
    a_traiter = ids_a_traiter(etat)
    anciennes = etat.get("verification", {}).get("par_exigence", {})
    journal = etat.get("journal", [])

    par_exigence = {}
    for section in etat["sections"]:
        id_ = section["exigence_id"]
        if id_ not in a_traiter and id_ in anciennes:
            par_exigence[id_] = anciennes[id_]  # section inchangée depuis le tour précédent
            continue
        controle = verifier_section(section)
        if controle["couverte"] and config.VERIFIER_FIDELITE_LLM:
            chunks = etat.get("documents", {}).get(id_, [])
            controle["affirmations_non_soutenues"], reponse = juger_fidelite(section, chunks)
            if reponse:
                journal = noter_appel({"journal": journal}, "verifier", reponse, exigence=id_)
        par_exigence[id_] = controle

    non_couvertes = [i for i, v in par_exigence.items() if not v["couverte"]]
    a_revoir = [
        i
        for i, v in par_exigence.items()
        if v["couverte"]
        and (v["citations_invalides"] or v["paragraphes_sans_source"] or v["affirmations_non_soutenues"])
    ]
    nb_paragraphes = sum(v["nb_paragraphes"] for v in par_exigence.values())
    nb_sans_source = sum(v["paragraphes_sans_source"] for v in par_exigence.values())

    verification = {
        "par_exigence": par_exigence,
        "exigences_non_couvertes": non_couvertes,
        "exigences_partielles": [i for i, v in par_exigence.items() if v["partielle"]],
        "exigences_a_revoir": a_revoir,
        "taux_paragraphes_sources": round(1 - nb_sans_source / nb_paragraphes, 3) if nb_paragraphes else 0.0,
        "ok": not non_couvertes and not a_revoir,
    }
    nouvel_etat = {**etat, "verification": verification, "journal": journal}
    return {**nouvel_etat, "brouillon": assembler_brouillon(nouvel_etat)}




# le brouillon pour validation humaine------------------------------

def assembler_brouillon(etat: Etat) -> str:
    """assemble la réponse en md avec les points à vérifier en tête"""
    ao = etat.get("ao", {})
    intitules = {e["id"]: e["intitule"] for e in etat.get("exigences", [])}
    lignes = [
        f"# Brouillon de réponse — {ao.get('titre', '')}",
        "",
        f"- **Acheteur :** {ao.get('acheteur', '')}",
        f"- **AO :** {ao.get('id_ao', '')}",
        "- **Statut :** brouillon généré automatiquement, à relire et valider par un humain",
        "",
    ]

    verification = etat.get("verification")
    if verification:
        lignes += ["## Points à vérifier en priorité", ""]
        for i in verification["exigences_non_couvertes"]:
            lignes.append(f"- **Non couverte** — {i} : {intitules.get(i, '')}")
        for i in verification["exigences_partielles"]:
            lignes.append(f"- **Partiellement couverte** — {i} : {intitules.get(i, '')}")
        for i in verification["exigences_a_revoir"]:
            lignes.append(f"- **À revoir** — {i} : {intitules.get(i, '')}")
            controle = verification["par_exigence"][i]
            for probleme in controle["affirmations_non_soutenues"]:
                lignes.append(f"  - non soutenu par les sources, {probleme}")
            if controle["citations_invalides"]:
                lignes.append(f"  - citations inexistantes : {', '.join(controle['citations_invalides'])}")
            if controle["paragraphes_sans_source"]:
                lignes.append(f"  - {controle['paragraphes_sans_source']} paragraphe(s) sans source")
        if verification["ok"]:
            lignes.append("- Aucune anomalie détectée par la vérification automatique.")
        lignes += ["", f"Part des paragraphes sourcés : {verification['taux_paragraphes_sources']:.0%}", ""]

    for section in etat.get("sections", []):
        lignes += [f"## {section['exigence_id']} — {section['intitule']}", "", section["texte"], ""]
        if section["sources"]:
            lignes.append("**Sources :**")
            for s in section["sources"]:
                page = f", p. {s['page']}" if s.get("page") else ""
                lignes.append(f"- [{s['ref']}] {s['source']}{page} (score {s['score']})")
            lignes.append("")
    return "\n".join(lignes)


def ecrire_brouillon(etat: Etat, dossier: Path | None = None) -> Path:
    """Écrit le brouillon dans data/processed/brouillons/<id_ao>.md pour relecture."""
    dossier = dossier or config.DOSSIER_BROUILLONS
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{etat['ao']['id_ao']}.md"
    chemin.write_text(etat["brouillon"], encoding="utf-8")
    return chemin


def executer_pipeline(id_ao: str) -> Etat:
    """Pipeline simple, sans agent : les quatre étapes enchaînées."""
    etat: Etat = {"ao": {"id_ao": id_ao}}
    return verifier(rediger(rechercher(analyser_ao(etat))))


def repondre_question(question: str, anciennete_max_ans: int | None = None) -> dict:

    exigence = {"id": "Q", "intitule": question, "critere_evaluation": "", "anciennete_max_ans": anciennete_max_ans}
    etat = verifier(rediger(rechercher({"ao": {"id_ao": "question"}, "exigences": [exigence]})))
    return {
        "section": etat["sections"][0],
        "controle": etat["verification"]["par_exigence"]["Q"],
        "chunks": etat["documents"]["Q"],
        "journal": etat.get("journal", []),
    }
