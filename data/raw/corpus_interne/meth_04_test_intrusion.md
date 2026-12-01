> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Fiche méthodologique — Test d'intrusion

*Version 4.0 — mise à jour du 20 janvier 2026. Prestation couverte par la qualification PASSI (portée « tests d'intrusion », depuis juin 2020).*

## Types de tests proposés

| Type | Position de l'auditeur | Objectif type | Durée type |
|---|---|---|---|
| Externe | Internet, boîte noire | Compromettre un service exposé, accéder au réseau interne | 3 à 5 jours |
| Interne | Poste standard d'agent, boîte grise (compte utilisateur fourni) | Obtenir les droits d'administrateur du domaine, accéder à des données sensibles | 4 à 6 jours |
| Applicatif web et API | Boîte grise, un compte par profil | Contourner l'authentification et le contrôle d'accès, accéder aux données d'autres utilisateurs | 3 à 8 jours |
| Mobile | Application Android et iOS | Analyse de l'application et des échanges avec l'API | 4 à 6 jours |
| Contrôle | Identique au test initial | Vérifier la correction des vulnérabilités critiques et majeures | 1 à 2 jours |

**Forfait test d'intrusion d'une application web standard** : 5 jours d'audit et 1,5 jour de rédaction.

## Méthodologie

- Applications : **OWASP Web Security Testing Guide** (version 4.2), **OWASP API Security Top 10**, OWASP MASVS pour le mobile.
- Infrastructure : reconnaissance, recherche de vulnérabilités, exploitation contrôlée, élévation de privilèges, mouvement latéral, sans action destructrice.

## Encadrement des tests

- **Convention d'audit** signée avant tout test : périmètre, adresses IP sources des auditeurs, plages horaires, comptes fournis, contacts, procédure d'arrêt d'urgence.
- Tests réalisés en heures ouvrées, sauf demande écrite du client.
- Aucune attaque par déni de service.
- Toute vulnérabilité critique est signalée **sous 4 heures ouvrées** au RSSI du client, par téléphone puis par écrit.
- Données collectées (preuves, identifiants, extractions) conservées sur des postes chiffrés et détruites après validation du rapport, avec procès-verbal.

## Cotation

Échelle à 4 niveaux (critique, majeur, modéré, mineur) et score **CVSS v3.1**. Chaque vulnérabilité comporte : description, preuve d'exploitation (captures), impact, recommandation, références.

## Livrables

- Rapport remis **15 jours ouvrés après la fin des tests**, avec synthèse managériale de 2 pages au plus.
- Tableau des vulnérabilités (format tableur).
- Note de contrôle après le test de contrôle.

## Résultats observés (missions 2024-2025)

Sur 31 tests d'intrusion internes réalisés en 2024 et 2025, les droits d'administrateur du domaine ont été obtenus dans **26 cas (84 %)**, en **2 jours** en médiane.

## Équipe type

Chef de mission : Intervenant B (OSCP, OSWE, évalué PASSI). Auditeur : Intervenant F (OSCP).
