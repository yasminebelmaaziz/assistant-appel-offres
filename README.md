# Assistant de réponse aux appels d'offres cybersécurité

Un assistant qui aide un cabinet de conseil à répondre aux **appels d'offres (AO) publics en cybersécurité** :
il lit le dossier de consultation, retrouve les bons documents dans le corpus interne de l'entreprise
et rédige un brouillon de réponse **en citant ses sources**, soumis ensuite à une validation humaine.

## Contexte et besoin

Pour répondre à un AO, les consultants doivent retrouver dans un corpus interne dispersé
les références de projets similaires, les CV adaptés et les méthodologies attendues.
Ce travail de recherche prend beaucoup de temps et se répète à chaque consultation.

Ce projet reconstruit sur des **données publiques** un prototype conçu lors d'un stage précédent,
pour répondre à ce besoin.

## Données

| Corpus | Contenu | Emplacement |
|---|---|---|
| Appels d'offres | 7 avis BOAMP cyber 2026 ; pour 5 d'entre eux, un RC et un CCTP **reconstitués** | `data/raw/appels_offres/` |
| Corpus interne | Cabinet de conseil en cybersécurité **fictif** et anonyme : 46 documents (3 présentations, 19 références, 11 CV anonymisés, 9 fiches méthodologiques, 4 anciennes réponses dont un mémoire de 4 500 mots) | `data/raw/corpus_interne/` |

Le corpus interne contient volontairement :
- des **trous** : aucun SOC managé ni qualification PRIS/PDIS, aucune référence en systèmes industriels ou de
  transport, aucun exercice Red Team, aucune agence à Marseille ;
- des **pièges** réalistes : plaquette et CV obsolètes à côté des versions
  actuelles, quasi-doublon d'une même mission, trois « faux amis » (audit qualité ISO 9001, audit de sécurité
  *incendie* abrégé « SSI », audit de conformité financière), une contradiction sur le délai de démarrage,
  un long mémoire technique, une mission commencée en 2022 et toujours en cours ;
- des références de plus et de moins de 3 ans.

Règle de date : `date` = date de fin de mission, ou date de dernière mise à jour pour un document qui n'est pas
une mission ou pour une mission en cours.

**Avertissement sur les données**
- Les RC et CCTP sont **reconstitués** : l'objet, l'acheteur, les lots et les codes CPV viennent des avis BOAMP réels,
  toutes les autres clauses sont fictives. Ce ne sont pas des documents officiels des acheteurs.
- Le corpus interne est **entièrement fictif**, généré pour reproduire un cas réel. Il ne contient aucune donnée
  d'entreprise réelle ni aucune donnée personnelle réelle.
- Le champ `origine` (`"reconstitué"`, `"fictif"` ou `"officiel"`) suit chaque document jusqu'aux chunks indexés.

## Fonctionnement

1. **Analyser l'AO** : extraire une liste structurée d'exigences du RC et du CCTP.
2. **Rechercher** : pour chaque exigence, retrouver les passages pertinents du corpus interne (RAG).
3. **Rédiger** : écrire chaque section de la réponse en citant les documents utilisés.
4. **Vérifier** : contrôler que chaque affirmation s'appuie sur une source et signaler les exigences non couvertes.
5. **Valider** : relecture et approbation par un humain.

## Architecture

```mermaid
flowchart LR
    A[data/raw<br/>PDF, MD + metadata.json] --> B[ingestion<br/>parsing, nettoyage,<br/>chunking, qualité]
    B --> C[data/processed<br/>silver + gold Parquet +<br/>rapport_qualite.json]
    C --> D[indexing<br/>embeddings e5 +<br/>Chroma]
    D --> E[pipeline<br/>analyser, rechercher,<br/>rédiger, vérifier]
    E --> H[agent<br/>LangGraph : boucle +<br/>validation humaine]
    E --> F[api<br/>FastAPI]
    H --> F
    G[evaluation] -.mesure.-> E
    L[pipeline/llm.py<br/>Mistral Small] -.-> E
```

```
├── config.py          tous les paramètres réglables
├── data/raw/          documents bruts (lecture seule)
├── data/processed/    couches silver et gold (Parquet), rapport qualité, brouillons
├── ingestion/         parsing, nettoyage, chunking, contrôles qualité
├── indexing/          embeddings et base vectorielle
├── pipeline/          llm.py (seul accès au LLM) et etapes.py (les 4 étapes)
├── agent/             graphe LangGraph
├── api/               API FastAPI
├── evaluation/        jeu de 45 questions, pièges du corpus, métriques, rapports
└── tests/             tests pytest (LLM et recherche simulés, aucun appel réseau)
```

### L'agent

```mermaid
flowchart LR
    S((début)) --> A[analyser_ao] --> R[rechercher] --> W[rediger] --> V[verifier]
    V -- "échec et tours < MAX_ITERATIONS" --> P[preparer_nouvelle_recherche<br/>top_k augmenté]
    P --> R
    V -- "ok ou tours épuisés" --> H[validation_humaine<br/>pause]
    H --> F[finaliser] --> E((fin))
```

### Les données : couches et contrôles

| Couche | Emplacement | Contenu |
|---|---|---|
| bronze | `data/raw/` | fichiers bruts (PDF, Markdown, `metadata.json`), jamais modifiés |
| silver | `data/processed/silver/documents.parquet` | une ligne par document (page de PDF ou fichier Markdown) : texte nettoyé, métadonnées typées (la date est une vraie date) |
| gold | `data/processed/gold/chunks.parquet` | une ligne par chunk, prête à indexer (ajoute `id_document`, `position`, `nb_tokens`) |

- **Validation de schéma** (`ingestion/schemas.py`, Pydantic) : chaque `metadata.json` est vérifié avant la lecture
  (champs obligatoires, dates ISO, codes CPV à 8 chiffres, valeurs autorisées pour `origine` et `type_document`,
  date limite postérieure à la publication, identifiant égal au nom du dossier). Un fichier invalide est mis de côté,
  avec la raison exacte dans le rapport qualité ; les autres continuent.
- **Rapport qualité** (`data/processed/rapport_qualite.json`) : échecs par étape (schéma, lecture), taux de lecture,
  documents vides, doublons, métadonnées manquantes, statistiques des chunks.
- **Requêtes SQL** sur les couches avec DuckDB : `python -m ingestion.requetes`
  (chunks par type, références de moins de 3 ans, volume par AO...).

### La recherche hybride

`indexing/recherche.py::rechercher_chunks()` combine deux classements :
- **vectoriel** (embeddings e5) : retrouve les passages de même sens, même formulés autrement ;
- **lexical BM25** (`indexing/lexical.py`) : retrouve les mots exacts, utile pour les sigles et termes rares (PASSI, PDIS, AIPD).

Les deux classements sont fusionnés par rangs (*Reciprocal Rank Fusion*), car leurs scores n'ont pas la même échelle.
Les mêmes filtres s'appliquent aux deux : corpus, type de document, et **date minimale**. Quand l'AO exige des
« références de moins de N ans », l'analyse extrait `anciennete_max_ans` et les documents plus anciens sont écartés.
`config.py::MODE_RECHERCHE` permet de revenir à la recherche vectorielle seule.

### La vérification

1. **Contrôles simples** : chaque paragraphe cite une source `[S1]`, et chaque citation existe.
2. **LLM juge** (désactivable avec `VERIFIER_FIDELITE_LLM`) : il liste les affirmations absentes des sources.
   Ce contrôle a été ajouté après avoir constaté que le LLM citait bien ses sources tout en leur faisant
   dire plus qu'elles ne disent (par exemple étendre la qualification PASSI aux systèmes industriels).

## Démonstration

`demo_presentation.ipynb` présente le projet en trois parties (contexte, démarche, résultats) : données interrogées
en SQL, recherche hybride et filtres, rédaction sourcée et vérification en direct, brouillon d'un vrai AO, graphiques
d'évaluation et limites illustrées. Il est enregistré déjà exécuté ; les cellules qui appellent le LLM relisent
le dernier rapport d'évaluation si l'API n'est pas joignable.

## Installation

Prérequis : Python 3.12.

```powershell
git clone git@github.com:yasminebelmaaziz/appel-offres-assistant.git
cd appel-offres-assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
Copy-Item .env.example .env   # puis renseigner MISTRAL_API_KEY dans .env
```

Le modèle d'embeddings (environ 1 Go) est téléchargé au premier lancement de l'indexation.

## Utilisation

```powershell
pytest                                            # tests (sans réseau)
python -m ingestion                               # validation, parsing, chunking, couches silver et gold
python -m ingestion.requetes                      # requêtes SQL DuckDB sur les couches
python -m indexing                                # embeddings et base vectorielle
python -m pipeline 26-9502_lacq_orthez_audit_ssi  # brouillon dans data/processed/brouillons/
python -m agent 26-9502_lacq_orthez_audit_ssi     # agent avec validation dans le terminal
python -m evaluation                              # rapport dans evaluation/rapports/
python -m evaluation --sans-llm --top-k 3         # recherche seule, autre top_k
python -m evaluation --sans-llm --mode vectorielle  # comparer avec la recherche vectorielle seule
uvicorn api.main:app --reload                     # API, documentation sur /docs
```

Routes de l'API : `GET /sante`, `POST /recherche`, `POST /reponse`, `POST /agent/demarrer`, `POST /agent/valider`.

## Choix techniques

| Sujet | Choix | Pourquoi |
|---|---|---|
| Validation des métadonnées | Pydantic | erreurs précises par champ, déjà utilisé pour le LLM et l'API |
| Stockage intermédiaire | Parquet (silver, gold) + DuckDB | colonnes typées, compressé, interrogeable en SQL sans serveur |
| Parsing PDF | `pypdf` | même qualité que `pdfplumber` sur ces PDF, 5 fois plus rapide |
| Chunking | 400 tokens, chevauchement 50, coupe entre deux phrases | e5 tronque au-delà de 512 tokens |
| Embeddings | `intfloat/multilingual-e5-base`, en local | bon en français, gratuit, aucune donnée envoyée à l'extérieur |
| Base vectorielle | Chroma, en local | aucune installation de serveur, filtres sur les métadonnées |
| LLM | Mistral Small (API) | entreprise européenne, offre gratuite, faible coût |
| Vérification | contrôles simples + LLM juge | les citations seules ne garantissent pas la fidélité |
| Agent | LangGraph | boucle conditionnelle et pause humaine natives |
| API | FastAPI | validation Pydantic et documentation automatique |

Critères de choix : coût, latence, souveraineté des données, simplicité.
Tous les paramètres sont dans `config.py`.

## Résultats

Paramètres : chunks de 400 tokens, `top_k = 5`, Mistral Small. Rapports complets dans `evaluation/rapports/`.

### Corpus actuel (cabinet fictif, 46 documents, 196 chunks, 45 questions)

45 questions (`evaluation/questions.json`), dont 5 sans réponse dans le corpus et 17 liées à un piège.

| Métrique | Hybride, avant corrections | Vectorielle (actuel) | Hybride + corrections (actuel) |
|---|---|---|---|
| Rappel@5 (documents attendus) | 0,87 | 0,85 | **0,93** |
| Passage contenant la réponse retrouvé | – | 87,5 % | 92,5 % |
| Précision@5 | 0,26 | 0,24 | 0,27 |
| Hallucination (5 questions sans réponse) | **0 / 5** | – | 0 / 5 |
| Refus à tort (40 questions avec réponse) | 0 / 40 | – | 0 / 40 |
| Éléments de réponse attendus présents | 81 % | – | 82,5 % |
| Paragraphes sourcés | 100 % | – | 100 % |
| Réponses jugées fidèles et pertinentes par le LLM juge | 83 % | – | **95 %** |
| Latence de génération (médiane) | 3,1 s | – | 3,1 s |
| Coût estimé au tarif payant (45 questions) | 0,022 $ | – | 0,023 $ |

Rapports : `rapport_20261130_114300` (avant corrections), `rapport_20261130_181021` (vectorielle, recherche seule),
`rapport_20261130_180948` (version actuelle).

**Anonymisation du corpus.** Le cabinet fictif portait d'abord un nom, répété dans presque tous les documents et
dans 9 questions. Il a été remplacé par « le cabinet », puis toutes les mesures ont été refaites. Le rappel est
passé de 0,87 à 0,93 : un mot présent partout ajoutait du bruit à la recherche, surtout à BM25. Q22, Q23 et Q38
retrouvent désormais leur document attendu. Q21 en perd un, mais sa réponse reste juste. La colonne « avant
corrections » a été mesurée avec ce nom.

Les corrections (détaillées ci-dessous) : documents remplacés exclus de la recherche, consigne « en cas de valeurs
contradictoires, retenir la source la plus récente », sources hors sujet écartées à la rédaction, juge qui contrôle
aussi la pertinence et chaque nombre avec son unité.

Le passage d'un corpus de 22 à 46 documents, avec des pièges, fait baisser le rappel (0,96 → 0,93) :
c'est attendu, et la recherche hybride apporte ici +8 points sur la vectorielle seule.

**Ce que révélaient les pièges, et ce qui a été corrigé**
- **Versions obsolètes** : la plaquette de 2021 et l'ancien CV de l'Intervenant B remontaient devant les
  versions actuelles (Q22 à Q24), et la réponse Q24 mélangeait 7 et 4 ans d'expérience.
  *Correction* : champ `remplace_par` dans `metadata.json` (validé par le schéma), documents remplacés marqués
  `obsolete` et exclus de la recherche ; consigne de retenir la valeur la plus récente quand deux sources se
  contredisent (le « 4 ans » venait d'une ancienne réponse de 2024, pas de l'ancien CV). Q22 et Q23 sont justes ;
  Q24 donne désormais une seule valeur (7 ans, d'après le mémoire de 2025), mais pas la valeur actuelle (8 ans) :
  le CV à jour n'apparaît pas dans les 10 premiers résultats de la recherche.
- **Long mémoire technique** : ses nombreux chunks semblaient occuper les 5 places. *Essai* : au plus 2 chunks par
  document. **Mesuré, cet essai n'apportait rien** (rappel identique) et faisait perdre le passage de la réponse
  de Q32 ; le mécanisme est gardé mais désactivé (`MAX_CHUNKS_PAR_DOCUMENT = None`). Sur Q32, la réponse confondait
  une durée et un montant sans que le juge le voie ; le juge vérifie maintenant chaque nombre avec son unité, et la
  réponse donne la bonne durée (12 semaines).
- **Faux ami « SSI »** (Q27) : la réponse décrivait l'audit de sécurité *incendie*, et le juge ne réagissait pas,
  car **il vérifiait la fidélité aux sources, pas la pertinence de la source choisie.**
  *Correction* : consigne de rédaction qui écarte les sources d'un autre domaine malgré un vocabulaire proche, et
  juge qui reçoit l'exigence et donne un avis de pertinence par paragraphe. La réponse cite désormais une vraie
  référence de sécurité des SI (dans la version actuelle, la référence attendue, classée 5e par la recherche).
- **Contradiction** sur le délai de démarrage (Q30) : la valeur officielle (10 jours ouvrés) est retenue.
- Les 5 questions sans réponse ne donnent lieu à aucune invention. Lors d'une évaluation intermédiaire
  (`rapport_20261130_120437`), Q64 (exercices Red Team) avait reçu une réponse « partielle » qui présentait des
  exercices de crise, sans alerte du contrôle de pertinence ; la version actuelle la déclare non couverte, mais ce
  comportement n'est pas garanti d'une exécution à l'autre.

### Historique : premier corpus (Hexapole, 22 documents, 19 puis 20 questions)

Ces résultats ont guidé les choix de conception (rédaction structurée, juge, recherche hybride).

| Métrique | v1 : rédaction libre | v2 : couverture décidée avant rédaction | v3 : v2 + recherche hybride |
|---|---|---|---|
| Rappel@5 (documents attendus retrouvés) | 0,93 | 0,93 | **0,96** |
| Précision@5 | 0,36 | 0,36 | 0,34 |
| Hallucination (questions sans réponse) | 4 / 4 | **0 / 4** | 0 / 4 |
| Refus à tort (« non couvert » alors que la réponse existe) | 0 / 15 | 0 / 15 | 0 / 16 |
| Éléments de réponse attendus présents | 97 % | 93 % | **100 %** |
| Paragraphes sourcés | 97 % | 100 % | 100 % |
| Réponses jugées fidèles par le LLM juge | non mesurable (juge trop bruité) | 73 % | 69 % |
| Latence de génération (rédaction + juge) | 4,3 s (moyenne) | 3,4 s (moyenne) | 3,3 s (médiane) |
| Latence de recherche (médiane) | – | – | 0,04 s |
| Coût estimé au tarif payant (toutes les questions) | 0,009 $ | 0,008 $ | 0,008 $ |

Les versions v1 et v2 portent sur 19 questions, la v3 sur 20 (les numéros de questions ci-dessous sont ceux de ce premier jeu, archivé hors du dépôt).

Recherche seule, vectorielle contre hybride (`python -m evaluation --sans-llm --mode ...`) : rappel 0,938 contre 0,958.
L'hybride corrige Q14 (rappel de 0 à 1 : les mots exacts « données », « clients », « stockées » retrouvent la
présentation) mais dégrade Q01 (de 1 à 0,33 : le sigle PASSI, très présent dans la présentation et les CV,
fait passer ces documents devant les références attendues).

**Agent en conditions réelles** (AO Lacq-Orthez) : 10 exigences extraites, dont une « références de moins de 3 ans »
correctement détectée ; 2 tours de recherche élargie pour 3 exigences en échec ; pause avant validation puis reprise ;
66 s et 30 appels au LLM au total.

**Ce que montrent ces résultats**
- **v1** : le LLM citait ses sources, mais inventait un SOC 24/7, une expertise ferroviaire et des exercices Red Team
  quand le corpus n'en parlait pas. Une consigne « signale ce qui manque » l'incitait à toujours rédiger quelque chose.
- **v2** : le LLM doit d'abord dire si les sources couvrent l'exigence (`complete`, `partielle`, `aucune`), en JSON, puis rédiger.
  Les 4 questions sans réponse sont toutes déclarées non couvertes.
- Sur un vrai AO (Tisséo, exigences orientées systèmes industriels), le rédacteur extrapole encore
  (par exemple « qualification PASSI incluant les systèmes industriels »), mais **le juge le détecte** et l'exigence
  est signalée en tête du brouillon : c'est le rôle de la validation humaine.
- La précision@5 est basse par construction : beaucoup de questions n'ont qu'un ou deux documents attendus.
- Échec de recherche identifié : Q14 (stockage des données clients), dont la réponse est une phrase noyée dans la présentation de l'entreprise.

## Limites et prochaines étapes

**Limites**
- Jeu d'évaluation de taille modeste (45 questions), écrit avec le corpus : résultats indicatifs.
- Le juge est le même modèle que le rédacteur ; il produit des faux positifs (des faits présents dans les sources
  signalés comme absents) et des faux négatifs (Q32). Il vérifie la fidélité, pas la pertinence (Q27). Ses avis doivent être relus.
- Les versions d'un même document doivent être déclarées à la main (`remplace_par`) ; un fait daté dans un document
  valide (ancienne réponse) n'est écarté que par la consigne de rédaction.
- Le contrôle de pertinence du juge n'est pas infaillible (Q64).
- Les PDF sont lus page par page ; les tableaux sans bordure sont extraits en texte brut.
- Le corpus interne est uniquement en Markdown.
- Une seule date par document : une mission en cours est datée de sa dernière mise à jour, ce qui ne dit pas depuis
  quand elle dure. Deux champs, `date_debut` et `date_fin` (vide si en cours), seraient plus justes.
- L'état de l'agent en pause est gardé en mémoire vive.
- L'agent fait plus d'appels au LLM que le pipeline simple (30 contre environ 21 sur l'AO Lacq-Orthez),
  car il retente des exigences réellement absentes du corpus, ce qu'une recherche plus large ne peut pas corriger.

**Prochaines étapes**
- Recherche : retrouver le CV à jour quand la question porte sur un intervenant (filtre `type_document = cv`
  quand l'exigence porte sur les moyens humains).
- Ingestion automatique des avis via l'API open data du BOAMP, en incrémental.
- Ingestion incrémentale : empreinte de chaque fichier, ne retraiter que les fichiers nouveaux ou modifiés.
- Orchestration (`Makefile` ou Prefect).
- Conteneurisation de l'API (Docker), la clé API passée en variable d'environnement.
- Découpage par sections (titres, articles du RC) et comparaison avec le découpage par phrases.
- Juge différent du rédacteur, et vérification manuelle d'un échantillon de jugements.
- Checkpointer persistant (SQLite ou Postgres) pour l'agent.
