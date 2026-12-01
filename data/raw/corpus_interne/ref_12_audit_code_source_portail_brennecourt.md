> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Référence — Audit de code source et test d'intrusion applicatif du portail citoyen de la Ville de Brennecourt

## Fiche synthétique

| Rubrique | Valeur |
|---|---|
| Client | Ville de Brennecourt (client fictif), 74 000 habitants |
| Type de client | Collectivité territoriale (commune) |
| Prestation | Audit de code source et test d'intrusion applicatif (web et API), qualifiés PASSI |
| Période | 4 novembre 2024 – 13 décembre 2024 |
| Montant | 22 800 € HT |
| Charge | 19 jours-homme |
| Équipe | Intervenant B (chef de mission, revue de code), Intervenant F (test d'intrusion applicatif) |

## Contexte

La ville faisait développer par un prestataire un portail citoyen (PHP, framework Symfony, API REST, environ 85 000 lignes de code) permettant les démarches en ligne et le paiement des services périscolaires. L'audit devait avoir lieu avant la mise en production prévue en janvier 2025.

## Prestations réalisées

- Revue de code outillée (analyse statique) puis revue manuelle ciblée des fonctions sensibles : authentification, gestion des sessions, contrôle d'accès, paiement, téléversement de fichiers.
- Test d'intrusion applicatif en boîte grise avec 3 profils (usager, agent, administrateur), selon la méthodologie OWASP.

## Résultats chiffrés

- **12 vulnérabilités** : **2 critiques** (injection SQL dans la recherche de dossiers, contournement du contrôle d'accès sur l'API de téléchargement des justificatifs), 4 majeures, 6 modérées.
- **100 % des vulnérabilités critiques et majeures corrigées** avant la mise en production, vérifiées lors d'un contrôle le 9 janvier 2025.
- 3 recommandations intégrées au cahier des charges de développement de la ville.

## Livrables

Rapport d'audit (58 pages) avec synthèse managériale de 2 pages, extraits de code commentés, note de contrôle.
