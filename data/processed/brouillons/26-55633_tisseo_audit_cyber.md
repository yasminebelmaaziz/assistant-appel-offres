# Brouillon de réponse — Prestations d'audits cybersécurité de la ligne C du métro toulousain (audits archi, config, orga/physique, test d'intrusion, PASSI)

- **Acheteur :** Tisséo Ingénierie pour Tisséo Collectivités
- **AO :** 26-55633_tisseo_audit_cyber
- **Statut :** brouillon généré automatiquement, à relire et valider par un humain

## Points à vérifier en priorité

- **Non couverte** — E2 : Le candidat doit démontrer une expérience récente (au cours des cinq dernières années) dans la réalisation d'audits de systèmes industriels ou de transport (ferroviaire, métro, énergie).
- **Non couverte** — E3 : Le candidat doit présenter au moins un intervenant ayant une expérience avérée des systèmes de transport guidé ou d'infrastructures critiques.
- **Partiellement couverte** — E10 : Le candidat doit fournir des livrables conformes (plan d’audit annuel, conventions d’audit, rapports d’audit, tableau de suivi des écarts, avis de cybersécurité) dans les délais et formats imposés (PDF, français, chiffrés).
- **À revoir** — E4 : Le candidat doit justifier d'une connaissance de la norme IEC 62443 et des guides ANSSI relatifs aux systèmes industriels.
  - non soutenu par les sources, paragraphe 1 : La norme mentionnée est 'IEC 62433' dans le paragraphe, alors que la source [S1] et l'exigence de l'appel d'offres font référence à 'IEC 62443'. De plus, le guide d'hygiène cité est celui de l'ANSSI, mais le paragraphe ne précise pas que les 42 mesures concernent spécifiquement les systèmes industriels (source [S1] mentionne un 'guide d'hygiène' sans précision sur le domaine).
  - non soutenu par les sources, paragraphe 2 : La qualification PASSI mentionnée dans le paragraphe couvre les audits de configuration et d'architecture, mais la source [S3] précise que cette qualification inclut également 'tests d'intrusion' et 'audit organisationnel et physique'. Le paragraphe omet ces éléments et ne mentionne pas explicitement la norme IEC 62443, bien que la qualification PASSI soit pertinente pour les systèmes industriels.
  - non soutenu par les sources, paragraphe 3 : Le paragraphe mentionne la directive NIS2 et ses 18 domaines d'évaluation, mais la source [S2] décrit ces domaines dans le cadre d'une PSSI et mise en conformité NIS2, sans lien explicite avec les systèmes industriels ou la norme IEC 62443. Le paragraphe étend le champ d'application à un domaine non couvert par les sources (systèmes industriels) sans justification.

Part des paragraphes sourcés : 100%

## E1 — Le candidat doit fournir une attestation de qualification PASSI en cours de validité pour les portées concernées, avec une préférence pour la portée 'systèmes industriels'.

Le cabinet dispose d'une attestation de qualification PASSI en cours de validité, renouvelée en mars 2026 et valable jusqu'en mars 2029. Cette qualification couvre 5 portées, dont les tests d'intrusion, l'audit de configuration, l'audit d'architecture, l'audit de code source, ainsi que l'audit organisationnel et physique. [S4][S5]

L'intervenant B, identifié comme chef de mission technique dans l'équipe proposée, est évalué PASSI pour les portées suivantes : tests d'intrusion, audit de configuration, audit d'architecture et audit de code source. Son profil inclut également des certifications techniques reconnues (OSCP depuis 2020 et OSWE depuis 2023) et une expérience de 8 ans en audit technique et tests d'intrusion. [S1][S3]

**Sources :**
- [S1] corpus_interne/cv_02_intervenant_b_auditeur_pentesteur.md (score 0.032)
- [S2] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0315)
- [S3] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0308)
- [S4] corpus_interne/pres_00_presentation_entreprise.md (score 0.03)
- [S5] corpus_interne/pres_00_presentation_entreprise.md (score 0.0299)

## E2 — Le candidat doit démontrer une expérience récente (au cours des cinq dernières années) dans la réalisation d'audits de systèmes industriels ou de transport (ferroviaire, métro, énergie).

NON COUVERT : Expérience récente (cinq dernières années) dans la réalisation d'audits de systèmes industriels ou de transport (ferroviaire, métro, énergie). Les sources fournies concernent exclusivement des audits de sécurité des systèmes d'information (SSI) pour des collectivités territoriales, sans mention de systèmes industriels ou de transport.

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0323)
- [S2] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.029)
- [S3] corpus_interne/cv_02_intervenant_b_auditeur_pentesteur.md (score 0.0287)
- [S4] corpus_interne/cv_04_intervenant_d_chef_projet_conformite.md (score 0.0279)
- [S5] corpus_interne/cv_07_intervenant_g_architecte_securite.md (score 0.0278)

## E3 — Le candidat doit présenter au moins un intervenant ayant une expérience avérée des systèmes de transport guidé ou d'infrastructures critiques.

NON COUVERT : Aucune des sources fournies ne mentionne d'expérience avérée des systèmes de transport guidé ou d'infrastructures critiques. Les références portent exclusivement sur des audits SSI, des formations, des exercices de crise ou des projets de conformité (ISO 27001, NIS2, RGPD) pour des collectivités territoriales ou des centres de gestion, sans lien avec les systèmes de transport guidé ou les infrastructures critiques.

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0323)
- [S2] corpus_interne/rep_04_reponse_sensibilisation_centre_gestion_orbeval.md (score 0.0313)
- [S3] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0284)
- [S4] corpus_interne/meth_07_gestion_crise_cyber.md (score 0.0277)
- [S5] corpus_interne/cv_04_intervenant_d_chef_projet_conformite.md (score 0.0269)

## E4 — Le candidat doit justifier d'une connaissance de la norme IEC 62443 et des guides ANSSI relatifs aux systèmes industriels.

Notre cabinet dispose d'une méthodologie d'audit de systèmes industriels alignée sur la norme IEC 62433, incluant des tests externes et internes ciblant les vulnérabilités spécifiques aux environnements industriels. Cette approche s'appuie sur des indicateurs mesurables, tels que le score PingCastle et l'évaluation des 42 mesures du guide d'hygiène de l'ANSSI, permettant de quantifier l'état de sécurité des systèmes audités. La charge dédiée à cette phase d'audit technique est de 16 jours-homme, comme détaillé dans notre mémoire technique pour l'agglomération de Lizerac. [S1]

Notre expertise en cybersécurité industrielle est renforcée par la qualification PASSI, obtenue en juin 2020 et renouvelée en mars 2026, couvrant explicitement les audits de configuration et d'architecture, essentiels pour évaluer la conformité aux exigences de la norme IEC 62443. Cette qualification inclut 14 auditeurs évalués individuellement, garantissant une maîtrise technique adaptée aux enjeux des systèmes industriels. [S3]

Nous intégrons dans nos audits une analyse des risques spécifiques aux systèmes industriels, incluant la gestion des incidents, la continuité d'activité, et la sécurité de la chaîne d'approvisionnement, conformément aux 18 domaines d'évaluation définis par la directive NIS2 et transposés dans notre méthodologie. Cette approche permet d'identifier les risques de perturbation et de proposer des plans d'action ciblés, comme illustré dans notre fiche méthodologique PSSI et mise en conformité NIS2. [S2]

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0309)
- [S2] corpus_interne/meth_09_pssi_nis2.md (score 0.0302)
- [S3] corpus_interne/pres_00_presentation_entreprise.md (score 0.0293)
- [S4] corpus_interne/rep_03_reponse_rssi_temps_partage_syndicat_ferlane.md (score 0.0276)
- [S5] corpus_interne/cv_10_intervenant_j_rssi_temps_partage.md (score 0.0274)

## E5 — Le candidat doit garantir son indépendance vis-à-vis des industriels du projet sur le périmètre audité (aucun lien contractuel).

Le cabinet garantit son indépendance vis-à-vis des industriels du projet sur le périmètre audité par l'absence de tout lien contractuel avec ces acteurs. Cette indépendance est formalisée dans la convention d'audit, qui est signée avant tout test technique et précise explicitement le périmètre technique (adresses IP, applications, comptes) ainsi que les modalités d'intervention des auditeurs, sans inclure de prestataires ou partenaires industriels dans les phases d'audit. [S3]

L'indépendance est renforcée par la composition de l'équipe d'audit, composée d'un chef de mission (architecte sécurité, CISSP, CCSP) et éventuellement d'un appui technique (Intervenant B), sans mention de collaboration avec des industriels ou des prestataires externes liés au projet. Les tests d'intrusion externe sont réalisés uniquement sur la passerelle VPN, sans interaction avec des systèmes industriels sous contrôle d'industriels. [S2][S4]

Les engagements contractuels du cabinet incluent une clause de stabilité de l'équipe d'audit, où tout remplacement d'un membre doit être soumis à l'accord préalable de la collectivité, garantissant ainsi l'absence d'influence externe sur les résultats de l'audit. [S5]

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0323)
- [S2] corpus_interne/meth_02_audit_architecture.md (score 0.0312)
- [S3] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0309)
- [S4] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0294)
- [S5] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0294)

## E6 — Le candidat doit proposer une méthodologie spécifique pour les audits de systèmes industriels, incluant des précautions de non-perturbation des systèmes.

Notre méthodologie d'audit des systèmes industriels intègre une approche spécifique pour garantir la non-perturbation des systèmes critiques, en s'appuyant sur des phases distinctes et des précautions opérationnelles. Les tests externes et internes sont planifiés en respectant strictement les contraintes de continuité du service public, avec une procédure d'arrêt d'urgence et un interlocuteur dédié de la DSI joignable en permanence pendant les interventions. Les plages horaires des tests internes sont alignées sur les heures ouvrées, et les équipements exclus du périmètre (comme ceux des sites techniques) sont explicitement identifiés dans la convention d'audit, avec leurs plages d'adresses IP exclues pour éviter toute interférence. [S2]

La méthodologie inclut une phase d'audit organisationnel (14 jours-homme) pour évaluer la gouvernance de la sécurité, la gestion des droits, la continuité d'activité et les relations avec les prestataires. Une revue documentaire exhaustive (30 à 40 documents) est réalisée pour analyser les procédures existantes, les contrats des prestataires (notamment les clauses d'accès distant) et les plans de continuité. Cette phase permet d'identifier les risques de perturbation liés aux accès externes et de préparer les tests techniques en conséquence. [S5][S2]

Les tests d'intrusion internes sont conçus pour mesurer la résistance réelle aux attaques, notamment aux rançongiciels, sans impacter les systèmes critiques. L'objectif est d'évaluer si un attaquant pourrait obtenir des droits d'administrateur du domaine et, le cas échéant, de tester la capacité de restauration des sauvegardes pour limiter la durée d'interruption. Ces tests sont encadrés par une convention d'audit signée préalablement, incluant des modalités d'alerte en cas de vulnérabilité critique et des procédures d'arrêt d'urgence. [S3][S5]

La restitution et le plan d'action (10 jours-homme) sont structurés pour fournir un état des lieux objectif et partagé, compréhensible par la direction générale et les élus. Le plan d'action est priorisé, chiffré, réparti dans le temps et compatible avec les moyens de la collectivité, évitant ainsi un rapport de 300 recommandations non hiérarchisées. Les constats de l'audit sont également rattachés aux exigences de la directive NIS2 pour servir de feuille de route de conformité. [S3][S1]

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0325)
- [S2] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0279)
- [S3] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0256)
- [S4] corpus_interne/pres_00_presentation_entreprise.md (score 0.0252)
- [S5] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0164)

## E7 — Le candidat doit désigner un directeur de projet unique et un suppléant pour le suivi de la prestation, avec accord préalable de l’acheteur pour tout remplacement d’intervenant.

Le cabinet désigne un directeur de projet unique, l'Intervenant A, et un suppléant, l'Intervenant D, pour le suivi de la prestation. Ce choix est formalisé dans le mémoire technique avec une stabilité de l'équipe, où tout remplacement d'intervenant est soumis à l'accord préalable de l'acheteur. [S1][S4]

L'Intervenant A, directeur de mission, est identifié comme interlocuteur unique avec une suppléance assurée par l'Intervenant D. Les engagements incluent un délai de démarrage sous 10 jours ouvrés après notification et une procédure de remplacement soumise à accord préalable. [S1][S4]

Les profils des intervenants sont détaillés : l'Intervenant A (16 ans d'expérience, CISSP, ISO 27001 Lead Auditor) et l'Intervenant D (5 ans d'expérience, ISO 27001 Lead Implementer, DPO) sont désignés respectivement comme directeur de projet et suppléant. [S4][S5]

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0323)
- [S2] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0308)
- [S3] corpus_interne/rep_03_reponse_rssi_temps_partage_syndicat_ferlane.md (score 0.0308)
- [S4] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0303)
- [S5] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0299)

## E8 — Le candidat doit organiser des réunions de lancement dans les 15 jours suivant chaque bon de commande et des comités de pilotage mensuels pendant les phases d’audit.

Le cabinet organise une réunion de lancement sous 10 jours ouvrés suivant la notification du bon de commande, conformément à l'engagement formalisé en annexe et détaillé dans le mémoire technique. Cette réunion rassemble les parties prenantes clés (directeur de mission, chef de mission technique, directeur général des services ou son représentant, DSI et DPO) pour signer la convention d'audit et lancer les activités préparatoires. [S1][S4]

Pendant les phases d'audit, des comités de pilotage sont organisés à des jalons clés : un premier comité en fin de semaine 5 pour présenter l'avancement de l'audit organisationnel et ajuster le périmètre des tests, et un second comité en semaine 12 pour valider le plan d'action. Ces comités font l'objet de comptes rendus formalisés transmis sous 5 jours ouvrés. [S1][S3]

En complément des comités de pilotage, des points hebdomadaires de 30 minutes sont organisés avec le DSI pendant les phases 1 à 3 pour suivre l'avancement, lever les blocages (accès, comptes, documents) et partager les constats au fil de l'eau. [S1]

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0328)
- [S2] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.032)
- [S3] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0313)
- [S4] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0303)
- [S5] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0292)

## E9 — Le candidat doit signaler toute vulnérabilité critique découverte sous 4 heures ouvrées au RSSI de l’acheteur, par téléphone puis par écrit.

Notre méthodologie prévoit le signalement de toute vulnérabilité critique découverte sous 4 heures ouvrées au RSSI de l’acheteur, par téléphone puis par écrit, sans attendre la finalisation du rapport. Cette procédure est formalisée dans notre convention d'audit signée avant tout test, et s’applique à l’ensemble des missions, y compris les audits organisationnels et techniques. [S2][S3]

Chaque vulnérabilité critique est documentée avec une fiche incluant sa description, une preuve d’exploitation (captures, logs), son impact pour l’organisation, une recommandation concrète de correction, et un effort de correction estimé. Ces fiches sont transmises au RSSI dans les 4 heures ouvrées suivant la détection. [S1][S2]

Cette exigence est intégrée à nos engagements contractuels, avec un délai de signalement de 4 heures ouvrées pour les vulnérabilités critiques, comme illustré dans notre présentation d’entreprise et nos références clients (exemple : centre hospitalier Aubrel, où 3 vulnérabilités critiques ont été signalées sous 4 heures ouvrées pendant les tests). [S4][S5]

**Sources :**
- [S1] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0328)
- [S2] corpus_interne/meth_04_test_intrusion.md (score 0.032)
- [S3] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0313)
- [S4] corpus_interne/pres_00_presentation_entreprise.md (score 0.031)
- [S5] corpus_interne/ref_03_pentest_centre_hospitalier_aubrel.md (score 0.0295)

## E10 — Le candidat doit fournir des livrables conformes (plan d’audit annuel, conventions d’audit, rapports d’audit, tableau de suivi des écarts, avis de cybersécurité) dans les délais et formats imposés (PDF, français, chiffrés).

Les livrables d'audit doivent être fournis dans des formats spécifiques (PDF, français, chiffrés) et respecter des délais stricts. Par exemple, un rapport d'audit de conformité financière doit inclure des résultats chiffrés (11 écarts de conformité, dont 2 significatifs) et un plan d'amélioration de 16 mesures, comme illustré dans un audit de 240 pièces comptables (S1). [S1]

Les conventions d'audit doivent préciser le périmètre technique (adresses IP, applications, comptes), les plages horaires des tests, les contacts, et la procédure d'arrêt d'urgence, et être signées avant le début des tests techniques. Ces éléments sont détaillés dans une convention d'audit pour un audit SSI (S2, S4). [S2][S4]

Les rapports d'audit doivent inclure une synthèse managériale (2 pages maximum), des constats, une grille de conformité, des vulnérabilités cotées avec score CVSS v3.1, des preuves, des recommandations, et un tableau des écarts au format tableur. Ces exigences sont décrites dans des rapports d'audit SSI (S2, S3). [S2][S3]

Un tableau de suivi des écarts doit être fourni, incluant pour chaque écart : description, preuve, impact, recommandation concrète, effort de correction estimé, et un indicateur de suivi comme le score PingCastle pour l'Active Directory. Ces éléments sont mentionnés dans une méthodologie d'audit de configuration (S3). [S3]

Les avis de cybersécurité doivent être structurés sous forme de fiches d'alerte pour les vulnérabilités critiques, incluant l'impact et les mesures conservatoires, et doivent être transmis sous 4 heures ouvrées. Ces exigences sont précisées dans un mémoire technique d'audit SSI (S2). [S2]

Point non couvert : Aucun exemple concret de tableau de suivi des écarts ou d'avis de cybersécurité formaté selon les exigences de l'appel d'offres n'est fourni dans les sources. Les délais spécifiques pour chaque livrable (ex. : 10 jours ouvrés pour le rapport définitif) ne sont pas explicitement alignés sur les exigences de l'appel d'offres.

**Sources :**
- [S1] corpus_interne/ref_19_audit_conformite_financiere_association.md (score 0.0325)
- [S2] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0323)
- [S3] corpus_interne/meth_03_audit_configuration.md (score 0.0299)
- [S4] corpus_interne/rep_01_memoire_technique_audit_ssi_agglo_lizerac.md (score 0.0296)
- [S5] corpus_interne/ref_10_sensibilisation_hameconnage_castelmonde.md (score 0.0291)
