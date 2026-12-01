"""Point d'entrée : python -m evaluation [--sans-llm] [--top-k N]

Pour chaque question de evaluation/questions.json :
- recherche : les documents attendus remontent-ils dans les top_k chunks ?
- génération (sauf --sans-llm) : la réponse est-elle sourcée, contient-elle
  les éléments attendus, et dit-elle « NON COUVERT » quand le corpus ne contient pas la réponse ?

Le rapport est écrit dans evaluation/rapports/ (JSON + tableau Markdown).
"""

import argparse
import json
import logging
import time
from datetime import datetime

import config
from evaluation.metriques import documents_distincts, estimer_cout, mediane, moyenne, precision, rappel, taux_elements
from indexing.recherche import date_minimale, index_bm25_par_defaut, rechercher_chunks
from indexing.vector_store import charger_modele
from pipeline.etapes import NON_COUVERT, rediger, verifier

logger = logging.getLogger("evaluation")


def evaluer_cas(cas: dict, top_k: int, avec_llm: bool, mode: str) -> dict:
    """Évalue une question : recherche, puis génération si demandée."""
    debut = time.perf_counter()
    chunks = rechercher_chunks(
        cas["question"],
        top_k=top_k,
        filtres={"corpus": config.CORPUS_RECHERCHE},
        date_min=date_minimale(cas.get("anciennete_max_ans")),
        mode=mode,
    )
    latence_recherche = round(time.perf_counter() - debut, 3)
    trouves = documents_distincts(chunks)

    resultat = {
        "id": cas["id"],
        "question": cas["question"],
        "sans_reponse": cas["sans_reponse"],
        "documents_trouves": trouves,
        "latence_recherche_s": latence_recherche,
    }
    if not cas["sans_reponse"]:
        resultat["rappel"] = rappel(cas["documents_attendus"], trouves)
        resultat["precision"] = precision(cas["documents_attendus"], trouves)
        # Plus exigeant que le rappel par document : le passage qui contient la réponse est-il retrouvé ?
        resultat["passage_avec_reponse"] = any(
            element.lower() in chunk["texte"].lower() for chunk in chunks for element in cas["elements_attendus"]
        )

    if avec_llm:
        # On réutilise les étapes du pipeline, avec la question comme exigence unique.
        etat = {
            "ao": {"id_ao": "evaluation"},
            "exigences": [{"id": cas["id"], "intitule": cas["question"], "critere_evaluation": ""}],
            "documents": {cas["id"]: chunks},
        }
        etat = verifier(rediger(etat))
        texte = etat["sections"][0]["texte"]
        controle = etat["verification"]["par_exigence"][cas["id"]]
        resultat.update(
            {
                "reponse": texte,
                "couverture": etat["sections"][0].get("couverture", ""),
                "repond_non_couvert": texte.upper().startswith(NON_COUVERT),
                "partielle": controle["partielle"],
                "affirmations_non_soutenues": controle["affirmations_non_soutenues"],
                "citations_invalides": controle["citations_invalides"],
                "paragraphes_sans_source": controle["paragraphes_sans_source"],
                "nb_paragraphes": controle["nb_paragraphes"],
                "latence_generation_s": sum(j["latence_s"] for j in etat.get("journal", [])),
                "tokens_entree": sum(j["tokens_entree"] for j in etat.get("journal", [])),
                "tokens_sortie": sum(j["tokens_sortie"] for j in etat.get("journal", [])),
            }
        )
        if not cas["sans_reponse"]:
            resultat["taux_elements"] = taux_elements(texte, cas["elements_attendus"])
    return resultat


def est_hallucination(resultat: dict) -> bool:
    """Pour une question sans réponse : le système prétend répondre ou écrit un texte non soutenu."""
    if resultat["repond_non_couvert"]:
        return False
    return resultat["couverture"] == "complete" or bool(resultat["affirmations_non_soutenues"])


def resumer(resultats: list[dict], top_k: int, avec_llm: bool, mode: str) -> dict:
    """Calcule les métriques globales à partir des résultats par question."""
    avec_reponse = [r for r in resultats if not r["sans_reponse"]]
    sans_reponse = [r for r in resultats if r["sans_reponse"]]
    resume = {
        "mode_recherche": mode,
        "top_k": top_k,
        "taille_chunk": config.TAILLE_CHUNK,
        "chevauchement": config.CHEVAUCHEMENT,
        "modele_embeddings": config.MODELE_EMBEDDINGS,
        "nb_questions": len(resultats),
        "rappel_moyen": moyenne([r["rappel"] for r in avec_reponse]),
        "precision_moyenne": moyenne([r["precision"] for r in avec_reponse]),
        "taux_passage_avec_reponse": moyenne([1.0 if r["passage_avec_reponse"] else 0.0 for r in avec_reponse]),
        "max_chunks_par_document": config.MAX_CHUNKS_PAR_DOCUMENT,
        "latence_recherche_mediane_s": mediane([r["latence_recherche_s"] for r in resultats]),
    }
    if avec_llm:
        tokens_entree = sum(r["tokens_entree"] for r in resultats)
        tokens_sortie = sum(r["tokens_sortie"] for r in resultats)
        nb_paragraphes = sum(r["nb_paragraphes"] for r in resultats)
        redigees = [r for r in resultats if not r["repond_non_couvert"]]
        resume.update(
            {
                "modele_llm": config.MODELE_MISTRAL,
                # Hallucination, sur les questions sans réponse dans le corpus : le système se dit
                # couvert entièrement, ou rédige un texte que le juge trouve non soutenu.
                # Une réponse partielle fidèle (« voici ce qu'on a, voici ce qui manque ») est acceptée.
                "taux_hallucination": moyenne([1.0 if est_hallucination(r) else 0.0 for r in sans_reponse]),
                "taux_non_couvert_strict": moyenne([1.0 if r["repond_non_couvert"] else 0.0 for r in sans_reponse]),
                # Refus à tort : le système dit « non couvert » alors que la réponse existe.
                "taux_refus_a_tort": moyenne([1.0 if r["repond_non_couvert"] else 0.0 for r in avec_reponse]),
                "taux_elements_moyen": moyenne([r["taux_elements"] for r in avec_reponse]),
                # Fidélité : part des réponses rédigées sans affirmation absente des sources (selon le juge).
                "taux_reponses_fideles": moyenne([0.0 if r["affirmations_non_soutenues"] else 1.0 for r in redigees]),
                "nb_reponses_partielles": sum(1 for r in resultats if r["partielle"]),
                "taux_paragraphes_sources": round(
                    1 - sum(r["paragraphes_sans_source"] for r in resultats) / nb_paragraphes, 3
                )
                if nb_paragraphes
                else 0.0,
                "citations_invalides": sum(len(r["citations_invalides"]) for r in resultats),
                "latence_generation_mediane_s": mediane([r["latence_generation_s"] for r in resultats]),
                "tokens_entree": tokens_entree,
                "tokens_sortie": tokens_sortie,
                "cout_estime_usd": round(estimer_cout(tokens_entree, tokens_sortie), 5),
            }
        )
    return resume


def tableau_markdown(resume: dict, resultats: list[dict]) -> str:
    """Met en forme le rapport en Markdown."""
    lignes = ["# Rapport d'évaluation", "", "| Métrique | Valeur |", "|---|---|"]
    lignes += [f"| {cle} | {valeur} |" for cle, valeur in resume.items()]
    lignes += [
        "",
        "## Détail par question",
        "",
        "| Id | Rappel | Précision | Non couvert | Partielle | Éléments "
        "| Affirmations non soutenues | Documents trouvés |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in resultats:
        lignes.append(
            f"| {r['id']}{' (sans réponse)' if r['sans_reponse'] else ''} "
            f"| {r.get('rappel', '–')} | {r.get('precision', '–')} "
            f"| {r.get('repond_non_couvert', '–')} | {r.get('partielle', '–')} | {r.get('taux_elements', '–')} "
            f"| {'; '.join(r.get('affirmations_non_soutenues', [])) or '–'} "
            f"| {', '.join(r['documents_trouves'])} |"
        )
    return "\n".join(lignes) + "\n"


def main() -> None:
    config.configurer_logs()
    parseur = argparse.ArgumentParser(description="Évaluation de la recherche et de la génération")
    parseur.add_argument("--sans-llm", action="store_true", help="évaluer seulement la recherche")
    parseur.add_argument("--top-k", type=int, default=config.TOP_K)
    parseur.add_argument("--mode", choices=["hybride", "vectorielle"], default=config.MODE_RECHERCHE)
    arguments = parseur.parse_args()
    avec_llm = not arguments.sans_llm

    questions = json.loads(config.FICHIER_QUESTIONS.read_text(encoding="utf-8"))
    # Chargement du modèle et de l'index avant de chronométrer : sinon la 1re question paie ce coût.
    charger_modele()
    index_bm25_par_defaut()
    resultats = []
    for cas in questions:
        logger.info("Question %s", cas["id"])
        resultats.append(evaluer_cas(cas, arguments.top_k, avec_llm, arguments.mode))
    resume = resumer(resultats, arguments.top_k, avec_llm, arguments.mode)

    horodatage = datetime.now().strftime("%Y%m%d_%H%M%S")
    config.DOSSIER_RAPPORTS_EVALUATION.mkdir(parents=True, exist_ok=True)
    base = config.DOSSIER_RAPPORTS_EVALUATION / f"rapport_{horodatage}"
    base.with_suffix(".json").write_text(
        json.dumps({"resume": resume, "resultats": resultats}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    base.with_suffix(".md").write_text(tableau_markdown(resume, resultats), encoding="utf-8")

    for cle, valeur in resume.items():
        logger.info("%s : %s", cle, valeur)
    logger.info("Rapport écrit : %s.md", base)


if __name__ == "__main__":
    main()
