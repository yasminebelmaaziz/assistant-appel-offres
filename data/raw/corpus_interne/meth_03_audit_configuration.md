> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Fiche méthodologique — Audit de configuration

*Version 2.6 — mise à jour du 3 mars 2026. Prestation couverte par la qualification PASSI (portée « audit de configuration », depuis juin 2020).*

## Objectif

Contrôler la configuration de composants du système d'information au regard des guides de durcissement et des bonnes pratiques, à partir d'extractions de configuration et de vérifications en lecture seule.

## Périmètres couverts et outils

| Composant | Outils et référentiels | Nombre indicatif de points de contrôle |
|---|---|---|
| Active Directory | PingCastle, BloodHound, revue manuelle des comptes à privilèges et des stratégies de groupe ; guide ANSSI sur l'Active Directory | 80 à 120 |
| Microsoft 365 / Entra ID | Extraction des paramètres, référentiel CIS Microsoft 365 | 63 |
| Pare-feu | Revue des règles (règles inutiles, trop larges, non journalisées), configuration d'administration | variable (revue exhaustive des règles) |
| Serveurs Windows et Linux | Référentiels CIS, scripts d'extraction | 40 à 60 par modèle de serveur |
| Virtualisation | Configuration des hyperviseurs, accès d'administration | 30 à 50 |
| Cloud Azure, OVHcloud | Référentiels CIS, revue des rôles | 150 à 200 |
| Sauvegardes | Configuration, isolement, **test de restauration** sur un échantillon | 20 + test |

## Déroulement type

1. Réunion de lancement et **convention d'audit** (périmètre, comptes fournis, plages horaires, procédure d'arrêt).
2. Extraction des configurations par le client ou par l'auditeur, en lecture seule.
3. Analyse outillée puis manuelle.
4. Échanges avec les administrateurs pour confirmer les constats.
5. Rapport et restitution.

Charge totale typique : **5 à 15 jours-homme** selon le nombre de composants.

## Cotation des vulnérabilités

Chaque écart est coté selon une échelle à 4 niveaux (critique, majeur, modéré, mineur), avec le score CVSS v3.1 lorsque l'écart correspond à une vulnérabilité connue. Chaque écart comporte : description, preuve, impact, recommandation concrète, effort de correction estimé.

## Indicateur de suivi

Pour l'Active Directory, le score PingCastle (0 à 100, un score élevé traduisant un risque élevé) est mesuré au démarrage et après correction. Exemple : de 78 à 12 pour une communauté d'agglomération en 2025 (voir ref_05).

## Livrables

Rapport avec synthèse managériale de 2 pages au plus, tableau des écarts (format tableur), procès-verbal de destruction des extractions.
