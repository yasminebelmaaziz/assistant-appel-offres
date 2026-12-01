> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Référence — Audit d'architecture et de configuration d'un environnement cloud Azure

## Fiche synthétique

| Rubrique | Valeur |
|---|---|
| Client | Office public de l'habitat de Vèdemont (client fictif), 9 800 logements, 290 agents |
| Type de client | Établissement public (office public de l'habitat) |
| Prestation | Audit d'architecture et audit de configuration Azure, qualifiés PASSI |
| Période | 9 mai 2023 – 7 juillet 2023 |
| Montant | 31 200 € HT |
| Charge | 27 jours-homme |
| Équipe | Intervenant G (chef de mission, architecte), Intervenant B (audit de configuration) |

## Contexte

L'office avait migré en 2022 son système d'information de gestion locative vers Microsoft Azure (3 abonnements, 74 machines virtuelles, 2 réseaux virtuels interconnectés au site principal par VPN).

## Prestations réalisées

- Revue de l'architecture : segmentation, flux, accès d'administration, interconnexions.
- Audit de configuration au regard du référentiel CIS Microsoft Azure Foundations Benchmark (version 2.0) : 156 contrôles.
- Revue des rôles et des identités privilégiées dans Entra ID (alors Azure AD).

## Résultats chiffrés

- Conformité au référentiel CIS : **54 %** des contrôles au démarrage.
- **9 machines virtuelles** exposant un service d'administration (RDP ou SSH) directement sur internet.
- **17 comptes** disposant du rôle « Propriétaire » sur un abonnement, ramenés à 3.
- 32 recommandations, dont 11 prioritaires.

## Livrables

Rapport d'audit (61 pages), schéma d'architecture cible, plan de remédiation.
