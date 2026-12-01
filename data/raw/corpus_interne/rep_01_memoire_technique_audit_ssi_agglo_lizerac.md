> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Mémoire technique — Audit de la sécurité du système d'information de la Communauté d'agglomération de Lizerac

*Ancienne réponse à appel d'offres. Consultation n° CAL-2025-SSI-01 (consultation fictive). Mémoire remis le 10 février 2025. Résultat : offre retenue le 24 mars 2025, pour un montant de 71 800 € HT (tranche ferme 62 400 € HT, tranche optionnelle 9 400 € HT).*

## Sommaire

1. Présentation du cabinet
2. Compréhension du besoin
3. Méthodologie
4. Équipe proposée
5. Planning
6. Références
7. Livrables
8. Sécurité et confidentialité des données de l'audit
9. Engagements et modalités de pilotage

---

## 1. Présentation du cabinet

Nous sommes un cabinet indépendant de conseil, d'audit et de formation en cybersécurité, créé à Lyon en mars 2016. Au 31 décembre 2024, le cabinet compte **92 collaborateurs**, dont 78 consultants et auditeurs, répartis entre Lyon (siège), Paris, Lille, Nantes et Bordeaux. Son chiffre d'affaires 2024 s'élève à **10,1 M€**, dont 56 % réalisés auprès du secteur public.

Le cabinet est **qualifié PASSI** depuis juin 2020. Depuis septembre 2023, la qualification couvre cinq portées : tests d'intrusion, audit de configuration, audit d'architecture, audit de code source, audit organisationnel et physique. L'ensemble des prestations demandées dans la présente consultation entre donc dans le périmètre de notre qualification. Le cabinet est également **certifié ISO/IEC 27001** depuis mars 2022 sur le périmètre de ses prestations d'audit, de conseil et de formation, ce qui garantit que les données que la Communauté d'agglomération nous confiera seront traitées dans un cadre maîtrisé et audité chaque année par un organisme tiers.

Le cabinet ne vend ni n'intègre aucun produit de sécurité. Nous n'avons aucun lien contractuel avec les prestataires informatiques actuels de la Communauté d'agglomération, ce que nous attestons dans la déclaration d'indépendance jointe à l'offre. Nos recommandations ne sont donc orientées vers aucune solution commerciale.

Depuis 2016, nous avons réalisé plus de 380 missions, dont une large majorité auprès de collectivités territoriales, de syndicats informatiques mutualisés et d'établissements publics. Cette connaissance du secteur public local nous permet de formuler des recommandations compatibles avec les contraintes budgétaires, les règles de la commande publique et la taille réduite des équipes informatiques des collectivités.

## 2. Compréhension du besoin

### 2.1 Le contexte de la Communauté d'agglomération

La Communauté d'agglomération de Lizerac regroupe 29 communes et compte environ 900 agents. Son système d'information, géré par une direction des systèmes d'information de 9 agents, comprend selon le cahier des charges :

- environ **610 postes de travail** et 140 terminaux mobiles ;
- **75 serveurs**, dont 68 virtualisés, répartis sur deux salles informatiques distantes de 4 km ;
- un réseau étendu reliant le siège et **22 sites distants** (piscines, médiathèques, centres techniques, crèches, déchetteries) ;
- un annuaire Active Directory unique et un tenant Microsoft 365 déployé en 2023 ;
- une trentaine d'applications métiers, dont une partie mutualisée avec les communes membres ;
- un site internet et un portail usagers permettant les démarches en ligne ;
- des accès distants VPN pour les agents en télétravail et pour 11 prestataires.

### 2.2 Les enjeux que nous avons identifiés

À la lecture du cahier des charges et des échanges de la séance de questions-réponses, nous retenons quatre enjeux principaux.

**Enjeu 1 — Disposer pour la première fois d'une vision d'ensemble.** La Communauté d'agglomération n'a jamais conduit d'audit global. Les actions de sécurité ont été menées au fil de l'eau (antivirus, pare-feu, sauvegardes), sans évaluation de leur efficacité. L'audit doit donc fournir un état des lieux objectif et partagé, compréhensible par la direction générale et les élus, et pas seulement par la DSI.

**Enjeu 2 — Se préparer à la directive NIS2.** Avec plus de 50 agents et un budget supérieur à 10 M€, la Communauté d'agglomération sera vraisemblablement classée entité importante au titre de la transposition de NIS2. Les constats de l'audit doivent donc être rattachés aux exigences de la directive afin que le plan d'action serve aussi de première feuille de route de conformité.

**Enjeu 3 — Mesurer la résistance réelle à un rançongiciel.** Plusieurs collectivités de la région ont été victimes d'attaques par rançongiciel en 2023 et 2024. La direction générale souhaite savoir concrètement si un attaquant qui obtiendrait l'accès au poste d'un agent pourrait prendre le contrôle de l'ensemble du système d'information, et en combien de temps. Les tests d'intrusion internes, avec l'objectif explicite d'obtenir les droits d'administrateur du domaine, répondent directement à cette question. Le test de restauration des sauvegardes demandé dans le cahier des charges est tout aussi important : c'est la capacité à restaurer qui détermine la durée d'interruption après une attaque.

**Enjeu 4 — Obtenir un plan d'action réaliste.** La DSI compte 9 agents et le budget d'investissement est contraint. Un rapport de 300 recommandations non hiérarchisées serait inutilisable. Le plan d'action doit être priorisé, chiffré, réparti dans le temps et compatible avec les moyens de la collectivité.

### 2.3 Les points d'attention

- **Continuité du service public** : les tests ne doivent pas perturber les services aux usagers. Nous proposons de réaliser les tests internes en heures ouvrées, avec une procédure d'arrêt d'urgence et un interlocuteur de la DSI joignable en permanence pendant les tests.
- **Périmètre exclu** : le cahier des charges exclut du périmètre les équipements propres aux sites techniques. Nous respecterons strictement cette exclusion : ces équipements ne seront ni analysés ni testés, et les plages d'adresses correspondantes seront exclues explicitement dans la convention d'audit.
- **Prestataires** : 11 prestataires disposent d'accès distants. Les contrats et les modalités d'accès seront examinés lors de l'audit organisationnel, et le test d'intrusion externe portera sur la passerelle VPN.
- **Sensibilité des données** : l'audit manipulera des données sensibles (configurations, condensats de mots de passe, données personnelles d'usagers). La section 8 détaille nos mesures de protection.

### 2.4 Ce que la Communauté d'agglomération obtiendra

À l'issue de la tranche ferme, la Communauté d'agglomération disposera :

- d'une note de maturité globale et d'une grille de conformité aux 42 mesures du guide d'hygiène informatique de l'ANSSI ;
- d'une correspondance entre les constats et les exigences de la directive NIS2 ;
- de la liste des vulnérabilités techniques, cotées et démontrées ;
- d'une réponse claire à la question « un attaquant interne peut-il prendre le contrôle du domaine, et en combien de temps ? » ;
- d'un plan d'action sur 3 ans, chiffré et priorisé ;
- d'une présentation adaptée aux élus.

À l'issue de la tranche optionnelle, elle pourra mesurer les progrès réalisés grâce à un test de contrôle.

## 3. Méthodologie

Notre démarche comprend cinq phases, précédées d'un lancement. Elle s'appuie sur nos fiches méthodologiques internes, maintenues dans le cadre de notre système de management ISO 27001 et de notre qualification PASSI.

### 3.1 Phase 0 — Lancement (semaine 1)

La réunion de lancement se tient au siège de la Communauté d'agglomération dans les 10 jours ouvrés suivant la notification. Elle réunit le directeur de mission, le chef de mission technique, le directeur général des services ou son représentant, le DSI et le DPO.

Elle permet de :

- valider le périmètre détaillé, dont le choix des deux sites distants représentatifs ;
- établir la liste des personnes à interroger et des documents à fournir ;
- valider la **convention d'audit** : périmètre technique (adresses IP, applications, comptes), adresses IP sources de nos auditeurs, plages horaires des tests, contacts, procédure d'arrêt d'urgence, modalités d'alerte en cas de vulnérabilité critique ;
- arrêter le planning détaillé et les dates des comités.

La convention d'audit est signée avant tout test technique. Aucun test ne commence sans elle.

### 3.2 Phase 1 — Audit organisationnel (semaines 2 à 5)

**Objectif.** Évaluer la gouvernance de la sécurité, la gestion des droits, la gestion des incidents, la continuité d'activité et la relation avec les prestataires.

**Revue documentaire.** Nous analysons l'ensemble des documents existants : charte informatique, procédures d'exploitation, procédure de gestion des arrivées et des départs, procédure de sauvegarde, plan de continuité ou de reprise s'il existe, contrats des prestataires (clauses de sécurité, de réversibilité, d'accès distant), délibérations relatives au numérique. Nous estimons ce volume à 30 à 40 documents.

**Entretiens.** Nous prévoyons **14 entretiens** d'une heure environ :

| Entretien | Personnes |
|---|---|
| Direction générale | DGS, DGA ressources |
| DSI | DSI, responsable infrastructure, responsable applications |
| Équipe informatique | 2 administrateurs, 1 technicien support |
| DPO | DPO mutualisé |
| Ressources humaines | Responsable RH (arrivées, départs, mobilités) |
| Finances et commande publique | Responsable de la commande publique (contrats des prestataires) |
| Services métiers | 4 services utilisateurs (état civil mutualisé, urbanisme, petite enfance, collecte des déchets) |

**Visite des sites.** Visite des deux salles informatiques et des deux sites distants retenus : contrôle d'accès physique, protection des équipements, alimentation électrique de secours, climatisation, détection et extinction d'incendie dans les salles.

**Évaluation.** Chacune des 42 mesures du guide d'hygiène informatique de l'ANSSI est cotée sur une échelle de 0 à 3 (0 : absente ; 1 : partielle, non formalisée ; 2 : formalisée, appliquée partiellement ; 3 : formalisée, appliquée et contrôlée). Chaque cotation est justifiée par une preuve (document, entretien, constat). Nous établissons en parallèle la correspondance avec les 18 domaines d'exigences de la directive NIS2.

**Charge : 14 jours-homme.**

### 3.3 Phase 2 — Audit technique (semaines 4 à 8)

**Audit d'architecture.** Revue des schémas réseau, de la segmentation entre le siège, les sites distants, les serveurs, l'administration et les accès invités ; revue des flux entre zones et des flux sortants ; revue de l'architecture des accès distants et de l'architecture d'administration. Les équipements propres aux sites techniques restent hors périmètre, conformément au cahier des charges.

**Audit de configuration de l'Active Directory.** Collecte en lecture seule avec PingCastle et BloodHound, puis revue manuelle :

- comptes à privilèges (membres des groupes d'administration, comptes de service, délégations) ;
- politique de mots de passe et comptes sans expiration ;
- objets de stratégie de groupe ;
- chemins d'attaque vers les administrateurs du domaine ;
- relations d'approbation et contrôleurs de domaine obsolètes.

Le score PingCastle (de 0 à 100, un score élevé traduisant un risque élevé) sera communiqué au démarrage ; il servira d'indicateur de suivi lors de la tranche optionnelle.

**Audit de configuration des serveurs et de la virtualisation.** Contrôle d'un échantillon de 10 serveurs représentatifs (contrôleurs de domaine, serveurs de fichiers, serveurs applicatifs, serveur de sauvegarde) et des hyperviseurs, au regard des référentiels CIS et des recommandations de l'ANSSI.

**Audit des pare-feu.** Revue exhaustive des règles des pare-feu du siège et des salles informatiques : règles inutiles, trop permissives, non journalisées ; sécurité de l'administration des pare-feu.

**Audit des sauvegardes.** Revue de l'architecture et de la configuration des sauvegardes (isolement par rapport au domaine, copie hors ligne ou immuable, chiffrement, rétention) et **test de restauration de 3 serveurs** choisis avec la DSI, dont un serveur applicatif métier. Nous mesurons le temps de restauration réel, que nous comparons aux attentes des services.

**Audit du tenant Microsoft 365.** Contrôle de 63 paramètres : authentification multifacteur, accès conditionnel, comptes d'administration, partage externe, règles de transfert de messagerie, journalisation et durée de conservation des journaux.

**Charge : 16 jours-homme.**

### 3.4 Phase 3 — Tests d'intrusion (semaines 6 à 9)

Les tests d'intrusion sont conduits selon notre fiche méthodologique « Test d'intrusion » et la convention d'audit signée.

**Test d'intrusion externe (boîte noire).** Depuis internet, sans information préalable autre que le nom de la collectivité et les plages d'adresses validées dans la convention :

- reconnaissance des adresses et services exposés ;
- recherche de vulnérabilités sur les services exposés et la passerelle VPN ;
- test du site internet et du portail usagers selon l'OWASP Web Security Testing Guide (version 4.2) : authentification, gestion des sessions, contrôle d'accès, injections, téléversement de fichiers ;
- exploitation contrôlée, sans action destructrice et sans déni de service.

Durée : 5 jours.

**Test d'intrusion interne (boîte grise).** Depuis un poste standard d'agent, avec un compte utilisateur sans privilège, sur le réseau du siège puis sur l'un des sites distants. Objectif : obtenir les droits d'administrateur du domaine et accéder aux données sensibles (ressources humaines, finances, données des usagers). Nous documentons pas à pas le chemin d'attaque et le temps nécessaire, afin que la direction générale dispose d'une réponse factuelle à sa question.

Durée : 5 jours.

**Campagne d'hameçonnage ciblée.** Avec l'accord écrit de la direction générale et après information des représentants du personnel, envoi d'un courriel piégé à **100 agents** tirés au sort, depuis une plateforme hébergée en France. Les agents qui cliquent voient immédiatement une page pédagogique. Les résultats sont présentés par direction, sans identification nominative.

**Alerte.** Toute vulnérabilité critique est signalée **sous 4 heures ouvrées** au DSI, par téléphone puis par écrit, sans attendre le rapport.

**Cotation.** Chaque vulnérabilité est cotée selon une échelle à 4 niveaux (critique, majeur, modéré, mineur) et, lorsqu'elle correspond à une vulnérabilité connue, selon le score CVSS v3.1. Chaque fiche comprend : description, preuve d'exploitation, impact pour la collectivité, recommandation concrète, effort de correction estimé.

**Charge : 13 jours-homme.**

### 3.5 Phase 4 — Restitution et plan d'action (semaines 10 à 12)

**Consolidation.** Nous rapprochons les constats organisationnels et techniques : par exemple, un mot de passe faible sur un compte de service (constat technique) s'explique souvent par l'absence de procédure de gestion des comptes de service (constat organisationnel). Le plan d'action traite la cause, pas seulement le symptôme.

**Plan d'action.** Le plan d'action distingue trois horizons :

| Horizon | Délai | Nature des actions |
|---|---|---|
| Actions rapides | moins de 3 mois | corrections de configuration, suppression de comptes inutiles, authentification multifacteur des accès distants, correctifs critiques |
| Moyen terme | 3 à 12 mois | segmentation du réseau, refonte des sauvegardes, procédure de gestion des incidents, sensibilisation |
| Structurantes | 12 à 36 mois | PSSI, plan de continuité, architecture d'administration sécurisée, mise en conformité NIS2 |

Chaque action est rattachée aux vulnérabilités et écarts qu'elle traite, et chiffrée en charge interne (jours d'agents) et en coût externe estimé (fourchette en euros HT). Le plan est fourni au format tableur pour que la DSI puisse l'utiliser comme outil de suivi.

**Restitutions.** Deux restitutions sont prévues :

1. une restitution technique de 3 heures à l'équipe informatique, pour expliquer chaque vulnérabilité et les corrections ;
2. une restitution de 1 h 30 au comité de direction, centrée sur les risques, les priorités et le budget ; un support simplifié peut être réutilisé devant les élus.

**Charge : 10 jours-homme.**

### 3.6 Tranche optionnelle — Test de contrôle (6 à 12 mois après le rapport)

Le test de contrôle vérifie la correction des vulnérabilités critiques et majeures. Il reprend les tests externes et internes sur les points concernés, mesure de nouveau le score PingCastle et l'état des 42 mesures du guide d'hygiène. Il donne lieu à une note de contrôle présentant l'évolution des indicateurs.

**Charge : 6 jours-homme.**

### 3.7 Synthèse de la charge

| Phase | Charge (jours-homme) |
|---|---|
| Phase 0 — Lancement | 2 |
| Phase 1 — Audit organisationnel | 14 |
| Phase 2 — Audit technique | 16 |
| Phase 3 — Tests d'intrusion | 13 |
| Phase 4 — Restitution et plan d'action | 10 |
| Pilotage et comités | 3 |
| **Total tranche ferme** | **58** |
| Tranche optionnelle — Contrôle | 6 |
| **Total** | **64** |

### 3.8 Maîtrise des risques liés à l'audit

Un audit technique comporte des risques pour le système audité. Nous les identifions dès le lancement et les traitons ainsi :

| Risque | Probabilité | Mesure de maîtrise |
|---|---|---|
| Indisponibilité d'un service pendant un test | faible | tests en heures ouvrées, aucun test de déni de service, procédure d'arrêt d'urgence, interlocuteur DSI joignable pendant les tests |
| Verrouillage de comptes utilisateurs | moyenne | aucune attaque par force brute sur les comptes nominatifs, tests de mots de passe limités à 2 essais par compte et validés avec la DSI |
| Confusion entre un test et une attaque réelle | moyenne | adresses IP sources communiquées à l'avance, information préalable du prestataire d'infogérance, journal des actions horodaté remis à la DSI |
| Fuite des données collectées | faible | postes chiffrés, hébergement en France, destruction avec procès-verbal (voir section 8) |
| Restauration de test perturbant la production | faible | restauration dans un environnement isolé, choisi avec la DSI |
| Indisponibilité d'un interlocuteur clé | moyenne | planning des entretiens validé au lancement, entretiens à distance possibles, report sans surcoût |
| Absence d'un intervenant du cabinet | faible | suppléant désigné pour chaque rôle, transmission documentée du dossier |

Chaque action réalisée pendant les tests d'intrusion est consignée dans un journal horodaté (date, heure, adresse IP source, cible, action). Ce journal est remis à la DSI avec le rapport. Il permet de distinguer nos actions d'une éventuelle activité malveillante concomitante.

### 3.9 Adaptation aux moyens de la collectivité

Notre expérience des collectivités nous conduit à formuler des recommandations proportionnées. Pour chaque vulnérabilité critique ou majeure, nous proposons lorsque c'est possible une mesure de contournement immédiate, sans coût, en attendant la correction définitive : par exemple, la désactivation d'un protocole obsolète ou la restriction d'un accès d'administration à quelques adresses. Nous privilégions les fonctions de sécurité déjà présentes dans les outils de la collectivité (Microsoft 365, Active Directory, pare-feu en place) avant de recommander tout nouvel investissement. Enfin, nous signalons les actions éligibles aux dispositifs de financement publics existants pour la cybersécurité des collectivités, afin d'aider la Communauté d'agglomération à les inscrire dans ses demandes de subvention.

## 4. Équipe proposée

L'équipe est stable pendant toute la durée de la mission. Tout remplacement d'un intervenant serait soumis à l'accord préalable de la Communauté d'agglomération, avec un profil de compétences au moins équivalentes.

### 4.1 Organisation

| Rôle | Intervenant | Charge |
|---|---|---|
| Directeur de mission, interlocuteur unique | Intervenant A | 7 jours |
| Chef de mission technique | Intervenant B | 21 jours |
| Auditeur organisationnel | Intervenant I | 16 jours |
| Auditeur technique | Intervenant F | 14 jours |
| Suppléant du directeur de mission | Intervenant D | — |

### 4.2 Profils

**Intervenant A — Directeur de mission.** 16 ans d'expérience en sécurité des systèmes d'information, dont 4 ans comme adjoint au RSSI d'une collectivité territoriale de 3 000 agents. Cofondateur du cabinet, il dirige le pôle gouvernance. Certifications : CISSP, ISO 27001 Lead Auditor, formation EBIOS Risk Manager. Évalué PASSI pour la portée audit organisationnel et physique. Il a dirigé l'audit global de la sécurité du SI de la Communauté de communes du Val de Ferlane en 2024, de périmètre comparable.

**Intervenant B — Chef de mission technique.** 7 ans d'expérience en audit technique et tests d'intrusion, plus de 60 audits réalisés au cabinet. Certifications : OSCP (2020), OSWE (2023). Évalué PASSI pour les portées tests d'intrusion, audit de configuration, audit d'architecture et audit de code source. Spécialiste de l'Active Directory et des environnements Microsoft 365.

**Intervenant I — Auditeur organisationnel.** 3 ans d'expérience en audit organisationnel et en gouvernance. Certifié ISO 27001 Lead Auditor (2024), formé à EBIOS Risk Manager. Il a conduit le volet organisationnel de l'audit du Val de Ferlane (14 entretiens, grille de conformité aux 42 mesures du guide d'hygiène).

**Intervenant F — Auditeur technique.** Ingénieur en cybersécurité, certifié eJPT, OSCP en préparation. Il intervient en appui du chef de mission sur les tests d'intrusion externes et applicatifs et sur la campagne d'hameçonnage.

**Intervenant D — Suppléant.** Chef de projet conformité, 5 ans d'expérience, certifié ISO 27001 Lead Implementer et DPO. Il connaît les exigences NIS2 et assure la suppléance du directeur de mission.

Les CV détaillés figurent en annexe.

## 5. Planning

Le planning ci-dessous est établi sur la base d'une notification début avril 2025. La durée totale de la tranche ferme est de **12 semaines**, de la réunion de lancement à la restitution au comité de direction.

| Semaine | Activité | Jalon |
|---|---|---|
| S1 | Réunion de lancement, signature de la convention d'audit, collecte documentaire | Convention d'audit signée |
| S2 – S3 | Revue documentaire, premiers entretiens | |
| S4 – S5 | Entretiens, visites de sites, début de l'audit technique (Active Directory, Microsoft 365) | Comité de pilotage n° 1 (fin S5) |
| S6 – S7 | Audit technique (serveurs, pare-feu, sauvegardes, test de restauration), test d'intrusion externe | |
| S8 – S9 | Test d'intrusion interne, campagne d'hameçonnage | Fin des tests (S9) |
| S10 | Consolidation, rédaction | |
| S11 | Remise du rapport provisoire (15 jours ouvrés après la fin des tests) | Rapport provisoire |
| S12 | Restitution technique, restitution au comité de direction | Comité de pilotage n° 2, restitution |
| S12 + 2 semaines | Remise du rapport définitif après prise en compte des remarques | Rapport définitif |
| 6 à 12 mois après | Tranche optionnelle : test de contrôle, note de contrôle | Note de contrôle |

Les dates précises seront arrêtées lors de la réunion de lancement. Nous pouvons adapter l'ordre des phases aux contraintes de la collectivité (périodes de congés, migration prévue, conseil communautaire).

## 6. Références

Le tableau ci-dessous présente des missions comparables réalisées au cours des trois dernières années. Les fiches détaillées figurent en annexe.

| Client (fictif) | Prestation | Période | Montant HT | Résultats clés |
|---|---|---|---|---|
| CC du Val de Ferlane | Audit global : organisationnel, technique, tests d'intrusion, hameçonnage | mars – juin 2024 | 68 400 € | 47 vulnérabilités dont 6 critiques ; administrateur du domaine obtenu en 3 h 40 ; plan d'action de 58 actions |
| SIIC de Corvenne | RSSI à temps partagé, PSSI, homologations | depuis septembre 2022 | 96 000 € par an | conformité au guide d'hygiène de 17 à 33 mesures sur 42 fin 2024 |
| Ville de Brennecourt | Audit de code source et test d'intrusion applicatif | novembre – décembre 2024 | 22 800 € | 12 vulnérabilités dont 2 critiques, toutes corrigées avant mise en production |
| Université de Quintaillac | Exercice de crise cyber | mars – avril 2024 | 18 600 € | 42 participants, 23 recommandations |
| OPH de Vèdemont | Audit d'architecture et de configuration Azure | mai – juillet 2023 | 31 200 € | 9 machines virtuelles exposant un service d'administration ; 32 recommandations |
| Commune de Mornay-sur-Vède | Réponse à incident après rançongiciel | novembre 2022 – janvier 2023 | 36 800 € | reprise des services prioritaires en 9 jours ouvrés, aucune rançon versée |

La référence du Val de Ferlane est la plus proche de la présente consultation : même type de collectivité, même structure en quatre phases, même exigence de plan d'action sur 3 ans. Lors du test de contrôle de mai 2025 prévu dans cette mission, nous mesurerons l'évolution du score PingCastle et des mesures du guide d'hygiène.

## 7. Livrables

| Livrable | Contenu | Format | Délai |
|---|---|---|---|
| Convention d'audit | Périmètre, adresses IP sources, plages horaires, contacts, procédure d'arrêt d'urgence | PDF signé | avant le début des tests |
| Comptes rendus des comités | Avancement, décisions, points d'attention | PDF | 5 jours ouvrés après chaque comité |
| Fiches d'alerte | Vulnérabilité critique, impact, mesure conservatoire | PDF chiffré | sous 4 heures ouvrées |
| Rapport d'audit organisationnel | Synthèse managériale (2 pages au plus), constats, grille de conformité aux 42 mesures, correspondance NIS2 | PDF + tableur | rapport provisoire en S11 |
| Rapport d'audit technique et de tests d'intrusion | Synthèse managériale (2 pages au plus), vulnérabilités cotées, preuves, recommandations, chemin d'attaque interne | PDF + tableur | 15 jours ouvrés après la fin des tests |
| Plan d'action sur 3 ans | Actions priorisées en 3 horizons, chiffrées, rattachées aux constats | Tableur | avec le rapport provisoire |
| Supports de restitution | Support technique, support pour le comité de direction et les élus | PDF | S12 |
| Rapport définitif | Version corrigée après remarques | PDF | 10 jours ouvrés après réception des remarques |
| Procès-verbal de destruction des données | Liste des données détruites, date, méthode | PDF signé | 30 jours après validation du rapport définitif |
| Note de contrôle (tranche optionnelle) | Évolution des vulnérabilités, du score PingCastle et de la conformité | PDF | 10 jours ouvrés après le test de contrôle |

Un exemple anonymisé de rapport d'audit est joint à l'offre.

## 8. Sécurité et confidentialité des données de l'audit

Les mesures suivantes s'appliquent à toutes nos missions et sont contrôlées dans le cadre de notre certification ISO 27001 :

- **Engagement individuel** : chaque intervenant signe l'engagement de confidentialité joint au dossier de consultation.
- **Postes dédiés et chiffrés** : les auditeurs utilisent des postes dédiés aux missions, avec chiffrement intégral du disque et authentification forte.
- **Hébergement en France** : les données de la mission sont stockées sur l'infrastructure interne du cabinet, en France. Aucun outil SaaS hors Union européenne ne traite de données de la collectivité.
- **Échanges chiffrés** : les livrables sont transmis par notre plateforme d'échange sécurisée hébergée en France ou par archive chiffrée, le mot de passe étant communiqué par un autre canal.
- **Destruction** : les données collectées (extractions, condensats, captures, preuves d'exploitation) sont détruites dans les 30 jours suivant la validation du rapport définitif. Un procès-verbal de destruction est remis.
- **RGPD** : pour les données personnelles traitées pendant l'audit, le cabinet agit comme sous-traitant au sens de l'article 28 du RGPD ; les engagements correspondants sont formalisés en annexe.

## 9. Engagements et modalités de pilotage

| Engagement | Valeur |
|---|---|
| Délai de démarrage après notification | réunion de lancement sous 10 jours ouvrés |
| Interlocuteur unique | Intervenant A, suppléé par l'Intervenant D |
| Alerte sur vulnérabilité critique | sous 4 heures ouvrées |
| Rapport provisoire | 15 jours ouvrés après la fin des tests |
| Correction d'un livrable après remarques | 10 jours ouvrés |
| Comités de pilotage | 2 comités pendant la tranche ferme, compte rendu sous 5 jours ouvrés |
| Stabilité de l'équipe | remplacement soumis à l'accord préalable de la collectivité |

**Comités de pilotage.** Le premier comité, en fin de semaine 5, présente l'avancement de l'audit organisationnel et les premiers constats techniques ; il permet d'ajuster le périmètre des tests d'intrusion si nécessaire. Le second comité, en semaine 12, valide le plan d'action.

**Points hebdomadaires.** Un point téléphonique de 30 minutes est organisé chaque semaine avec le DSI pendant les phases 1 à 3, afin de suivre l'avancement, lever les blocages (comptes, accès, documents) et partager les constats au fil de l'eau.

**Démarche environnementale.** Les entretiens qui ne nécessitent pas de présence physique peuvent être conduits à distance. Les déplacements de l'équipe depuis Lyon et Bordeaux sont réalisés en train. Nous estimons à 6 le nombre de déplacements sur site pour la tranche ferme : lancement, entretiens et visites (2 déplacements), tests internes (2 déplacements), restitution.

**Après la mission.** Pendant 3 mois après la remise du rapport définitif, la DSI peut nous poser par écrit des questions sur la mise en œuvre des recommandations, sans surcoût, dans la limite de 2 jours-homme.

---

*Annexes à l'offre (non reproduites dans ce document) : CV des intervenants, attestation de qualification PASSI, certificat ISO 27001, fiches de références détaillées, exemple anonymisé de rapport d'audit, déclaration d'indépendance, engagement de confidentialité signé.*
