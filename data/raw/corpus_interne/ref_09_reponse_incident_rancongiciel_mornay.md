> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Référence — Réponse à incident après une attaque par rançongiciel à la commune de Mornay-sur-Vède

## Fiche synthétique

| Rubrique | Valeur |
|---|---|
| Client | Commune de Mornay-sur-Vède (client fictif), 18 500 habitants, 260 agents |
| Type de client | Collectivité territoriale (commune) |
| Prestation | Investigation numérique, accompagnement de la cellule de crise, plan de reconstruction, retour d'expérience |
| Période | 14 novembre 2022 – 20 janvier 2023 |
| Montant | 36 800 € HT |
| Charge | 41 jours-homme |
| Équipe | Intervenant E (responsable de l'intervention), Intervenant B (investigation technique), Intervenant G (architecture de reconstruction) |

## Contexte

Le lundi 14 novembre 2022, les agents de la commune ont constaté le chiffrement de 14 serveurs sur 16 et l'affichage d'une demande de rançon. Les sauvegardes en ligne avaient également été chiffrées. La commune a sollicité le cabinet à 9 h 10 ; un premier consultant était sur site à 15 h le même jour.

## Prestations réalisées

- Accompagnement de la cellule de crise : 11 réunions de crise, préparation des décisions, aide à la communication interne et externe.
- Accompagnement des démarches : dépôt de plainte, notification de violation de données à la CNIL sous 72 heures, déclaration à l'ANSSI.
- Investigation numérique : collecte et analyse des journaux de 16 serveurs et 30 postes, établissement de la chronologie de l'attaque.
- Plan de reconstruction : reconstruction de l'Active Directory, restauration à partir d'une sauvegarde hors ligne de 9 jours, durcissement des serveurs reconstruits.
- Retour d'expérience avec les élus et la direction générale le 20 janvier 2023.

## Résultats chiffrés

- Point d'entrée identifié : un accès VPN sans authentification multifacteur, avec un mot de passe compromis ; **temps de présence de l'attaquant avant chiffrement : 11 jours**.
- **Aucune rançon versée.**
- Reprise des services prioritaires (état civil, paie, finances) en **9 jours ouvrés**.
- Retour à un fonctionnement complet en **7 semaines**.
- Perte de données limitée à **9 jours** de production sur 2 applications.
- **17 recommandations** de retour d'expérience, dont l'authentification multifacteur sur tous les accès distants, mise en place en décembre 2022.

## Livrables

Journal de crise, rapport d'investigation (52 pages), plan de reconstruction, rapport de retour d'expérience.
