> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Référence — Audit de configuration Active Directory et Microsoft 365 de la Communauté d'agglomération de Vèdemont

## Fiche synthétique

| Rubrique | Valeur |
|---|---|
| Client | Communauté d'agglomération de Vèdemont (client fictif), 1 450 agents |
| Type de client | Collectivité territoriale (communauté d'agglomération) |
| Prestation | Audit d'architecture et audit de configuration (Active Directory, Microsoft 365, pare-feu), qualifiés PASSI |
| Période | 5 mai 2025 – 11 juillet 2025 |
| Montant | 38 900 € HT |
| Charge | 34 jours-homme |
| Équipe | Intervenant B (chef de mission), Intervenant G (architecte sécurité) |

## Contexte

Après la compromission d'une commune voisine, la communauté d'agglomération voulait vérifier la robustesse de son annuaire Active Directory (2 domaines, 1 700 comptes utilisateurs) et de son tenant Microsoft 365, et faire auditer son architecture réseau avant un projet de segmentation.

## Prestations réalisées

- Audit d'architecture : revue des schémas, de 12 zones réseau et des flux entre zones.
- Audit de configuration Active Directory : outil PingCastle, outil BloodHound, revue manuelle de 214 comptes à privilèges et de 96 objets de stratégie de groupe.
- Audit de configuration Microsoft 365 et Entra ID : 63 points de contrôle (accès conditionnel, authentification multifacteur, partage externe, journalisation).
- Audit de configuration de 4 pare-feu (revue de 1 180 règles).

## Résultats chiffrés

- Score PingCastle : **78 / 100** au démarrage, **12 / 100** après mise en œuvre des corrections (mesure d'octobre 2025).
- **41 chemins d'attaque** vers les administrateurs du domaine identifiés par BloodHound, ramenés à 2.
- **38 % des règles de pare-feu** jugées inutiles ou trop permissives (448 règles).
- Authentification multifacteur : 27 % des comptes couverts au démarrage, 98 % en octobre 2025.
- Plan de segmentation en 5 zones de confiance livré et validé.

## Livrables

Rapport d'audit (73 pages) avec synthèse managériale de 2 pages, plan de remédiation priorisé, schéma d'architecture cible, procès-verbal de destruction des données.
