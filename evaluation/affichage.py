import json
from pathlib import PurePosixPath


import duckdb
import matplotlib.pyplot as plt
from IPython.display import Markdown, display

import config


from evaluation.metriques import documents_distincts, moyenne, rappel
from indexing.recherche import date_minimale, rechercher_chunks
from pipeline.etapes import repondre_question

RAPPORT_FINAL = "rapport_20261130_180948"  #éval de la dernière verison
COULEURS = ["#9aa5b1", "#4a6fa5", "#2e8b57"]





# les données

def charger_rapport(nom: str) -> dict:
    chemin = config.DOSSIER_RAPPORTS_EVALUATION / f"{nom}.json"
    return json.loads(chemin.read_text(encoding="utf-8"))


def charger_questions() -> dict:
    return {q["id"]: q for q in json.loads(config.FICHIER_QUESTIONS.read_text(encoding="utf-8"))}


def requete(sql: str) -> list[dict]:
    """exec requête DuckDB"""
    resultat = duckdb.sql(sql.format(silver=config.FICHIER_SILVER.as_posix(), gold=config.FICHIER_GOLD.as_posix()))
    return [dict(zip(resultat.columns, ligne, strict=True)) for ligne in resultat.fetchall()]


def repondre_ou_relire(id_question: str) -> dict:
    question = charger_questions()[id_question]
    display(Markdown(f"**Question {id_question} :** {question['question']}"))
    try:
        return repondre_question(question["question"], question.get("anciennete_max_ans"))
    except Exception as erreur:  # noqa: BLE001 - la démo ne doit jamais s'arrêter
        display(Markdown(f"*LLM indisponible ({type(erreur).__name__}) : réponse relue dans {RAPPORT_FINAL}.*"))
        enregistre = {r["id"]: r for r in charger_rapport(RAPPORT_FINAL)["resultats"]}[id_question]
        section = {"texte": enregistre["reponse"], "couverture": enregistre.get("couverture", ""), "sources": []}
        controle = {
            "affirmations_non_soutenues": enregistre["affirmations_non_soutenues"],
            "citations_invalides": enregistre["citations_invalides"],
        }
        return {"section": section, "controle": controle, "chunks": [], "journal": []}






#tableaux

def tableau(lignes: list[dict], colonnes: list[str] | None = None) -> None:
    """affiche une liste de dictionnaires sous forme de tableau MD"""
    if not lignes:
        display(Markdown("*(aucun résultat)*"))
        return
    colonnes = colonnes or list(lignes[0])
    texte = ["| " + " | ".join(colonnes) + " |", "|" + "---|" * len(colonnes)]
    for ligne in lignes:
        cellules = [str(ligne.get(c, "")).replace("|", "/").replace("\n", " ") for c in colonnes]
        texte.append("| " + " | ".join(cellules) + " |")
    display(Markdown("\n".join(texte)))


def extrait(texte: str, longueur: int) -> str:
    lignes = [ligne for ligne in texte.split("\n") if not ligne.startswith("> **Document fictif**")]
    propre = " ".join(ligne.lstrip("#> ").strip() for ligne in lignes if ligne.strip())
    return propre[:longueur] + "…"


def fichiers_trouves(chunks: list[dict], attendus: list[str] | None = None) -> str:
    vus, morceaux = set(), []
    for chunk in chunks:
        nom = PurePosixPath(chunk["metadonnees"]["source"]).name
        if nom not in vus:
            vus.add(nom)
            marque = " (attendu)" if attendus and nom in attendus else ""
            morceaux.append(f"{nom} ({chunk['metadonnees'].get('date', '')[:4]}){marque}")
    return "\n    ".join(morceaux)


def tableau_chunks(chunks: list[dict], longueur_extrait: int = 90) -> None:
    """Affiche les résultats d'une recherche : rang, fichier, type, date, score, extrait."""
    tableau(
        [
            {
                "rang": rang,
                "fichier": PurePosixPath(c["metadonnees"]["source"]).name,
                "type": c["metadonnees"].get("type_document", ""),
                "date": c["metadonnees"].get("date", ""),
                "score": c["score"],
                "extrait": extrait(c["texte"], longueur_extrait),
            }
            for rang, c in enumerate(chunks, start=1)
        ]
    )


def afficher_reponse(resultat: dict) -> None :
    section, controle = resultat["section"], resultat["controle"]
    sources = "\n".join(f"- [{s['ref']}] {PurePosixPath(s['source']).name}" for s in section["sources"])
    problemes = controle["affirmations_non_soutenues"] + [
        f"citation inexistante : {c}" for c in controle["citations_invalides"]
    ]
    verdict = "\n".join(f"- Attention : {p}" for p in problemes) or "- aucun problème détecté"
    
    display(
        Markdown(
            f"**Couverture décidée par le LLM :** `{section.get('couverture', '')}`\n\n"
            f"> {section['texte'].replace(chr(10), chr(10) + '> ')}\n\n"
            f"**Sources fournies au LLM :**\n{sources}\n\n**Contrôle (citations + juge) :**\n{verdict}"
        )
    )






#mesures rejouées en direct (sans LLM)


def mesurer_recherche(mode: str, top_k: int | None = None) -> dict:
    """Rejoue la recherche sur les questions d'évaluation (sans LLM) et renvoie deux mesures :
    - rappel : part des documents attendus retrouvés ;
    - passage : part des questions dont un passage retrouvé contient la réponse attendue.
    """
    rappels, passages = [], []
    for q in charger_questions().values():
        if q["sans_reponse"]:
            continue
        chunks = rechercher_chunks(
            q["question"],
            top_k=top_k,
            filtres={"corpus": config.CORPUS_RECHERCHE},
            date_min=date_minimale(q.get("anciennete_max_ans")),
            mode=mode,
        )
        rappels.append(rappel(q["documents_attendus"], documents_distincts(chunks)))
        passages.append(
            1.0 if any(e.lower() in c["texte"].lower() for c in chunks for e in q["elements_attendus"]) else 0.0
        )
    return {"rappel": moyenne(rappels), "passage": moyenne(passages)}


# --- Graphiques ---------------------------------------------------------------------------


def barres_groupees(titre: str, metriques: list[str], series: dict[str, list[float]], note: str = "") -> None:
    """Barres groupées : une série par version, une barre par métrique (valeurs entre 0 et 1)."""
    figure, axe = plt.subplots(figsize=(9, 3.8))
    largeur = 0.8 / len(series)
    for i, (nom, valeurs) in enumerate(series.items()):
        positions = [x + i * largeur for x in range(len(metriques))]
        barres = axe.bar(positions, valeurs, largeur, label=nom, color=COULEURS[i % len(COULEURS)])
        axe.bar_label(barres, labels=[f"{v:.0%}" for v in valeurs], fontsize=8, padding=2)
    axe.set_xticks([x + largeur * (len(series) - 1) / 2 for x in range(len(metriques))], metriques, fontsize=9)
    axe.set_ylim(0, 1.15)
    axe.set_yticks([])
    axe.spines[["top", "right", "left"]].set_visible(False)
    axe.set_title(titre, fontsize=11, loc="left")
    axe.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
    if note:
        figure.text(0.01, -0.04, note, fontsize=8, color="#555555")
    plt.show()


def histogramme_tokens(tailles: list[int]) -> None:
    """Distribution de la taille des chunks, avec la limite choisie et celle du modèle."""
    figure, axe = plt.subplots(figsize=(8, 3))
    axe.hist(tailles, bins=20, color=COULEURS[1])
    axe.axvline(config.TAILLE_CHUNK, color="#2e8b57", linestyle="--", label=f"TAILLE_CHUNK = {config.TAILLE_CHUNK}")
    axe.axvline(512, color="#c0392b", linestyle=":", label="limite du modèle e5 = 512")
    axe.set_xlabel("tokens par chunk")
    axe.set_ylabel("nombre de chunks")
    axe.spines[["top", "right"]].set_visible(False)
    axe.legend(frameon=False, fontsize=8)
    axe.set_title(f"{len(tailles)} chunks", fontsize=11, loc="left")
    plt.show()
