> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Référence — Audit global de la sécurité du SI de la Communauté de communes du Val de Ferlane

## Fiche synthétique

| Rubrique | Valeur |
|---|---|
| Client | Communauté de communes du Val de Ferlane (client fictif), 24 communes, 41 000 habitants |
| Type de client | Collectivité territoriale (intercommunalité) |
| Prestation | Audit organisationnel, audit technique et tests d'intrusion, qualifiés PASSI |
| Période | 4 mars 2024 – 28 juin 2024, contrôle en mai 2025 |
| Montant | 68 400 € HT (tranche ferme 59 200 € HT, tranche de contrôle 9 200 € HT) |
| Charge | 74 jours-homme |
| Équipe | Intervenant A (directeur de mission), Intervenant B (chef de mission technique), Intervenant F (auditeur), Intervenant I (auditeur organisationnel) |

## Contexte

La Communauté de communes du Val de Ferlane gère un système d'information de 380 postes de travail, 42 serveurs virtualisés répartis sur deux salles, une messagerie Microsoft 365 et un portail usagers. Son service informatique compte 4 agents. Aucun audit global n'avait été réalisé avant 2024. La collectivité souhaitait un état des lieux et un plan d'action réaliste sur trois ans, dans la perspective de la directive NIS2.

## Prestations réalisées

1. **Audit organisationnel** : 14 entretiens (direction générale, service informatique, DPO, 6 services utilisateurs), revue de 37 documents, évaluation des 42 mesures du guide d'hygiène informatique de l'ANSSI.
2. **Audit d'architecture** du réseau étendu reliant le siège et 18 sites distants.
3. **Audit de configuration** : Active Directory (outil PingCastle et revue manuelle des comptes à privilèges), pare-feu, hyperviseurs, sauvegardes avec test de restauration de 3 serveurs, tenant Microsoft 365.
4. **Tests d'intrusion** : externe en boîte noire (47 adresses IP exposées, site internet, portail usagers), interne en boîte grise depuis un poste standard d'agent.
5. **Campagne d'hameçonnage simulé** sur 100 agents.
6. **Restitution** au comité de direction et plan d'action sur 3 ans.
7. **Tranche de contrôle** : test d'intrusion de contrôle en mai 2025.

## Résultats chiffrés

- **47 vulnérabilités** identifiées, dont **6 critiques**, 13 majeures, 19 modérées et 9 mineures.
- Droits d'**administrateur du domaine obtenus en 3 h 40** lors du test interne, par l'exploitation d'un mot de passe réutilisé sur un compte de service.
- Score PingCastle initial : **82 / 100** (plus le score est élevé, plus le risque est élevé).
- Conformité au guide d'hygiène ANSSI : **19 mesures sur 42** appliquées au démarrage.
- Hameçonnage simulé : **34 % de clics** et 11 % de saisies d'identifiants.
- Plan d'action de **58 actions** : 21 actions rapides (moins de 3 mois), 25 à moyen terme, 12 structurantes, chiffrées à 186 000 € HT de coûts externes sur 3 ans.
- Contrôle de mai 2025 : **5 des 6 vulnérabilités critiques corrigées**, score PingCastle ramené à **24 / 100**, 31 mesures sur 42 du guide d'hygiène appliquées.

## Livrables

Convention d'audit signée, rapport d'audit organisationnel (64 pages), rapport d'audit technique et de tests d'intrusion (112 pages) avec synthèse managériale de 2 pages, grille de conformité au guide d'hygiène, plan d'action au format tableur, support de restitution, procès-verbal de destruction des données.
