> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Fiche méthodologique — Audit d'architecture

*Version 2.4 — mise à jour du 3 mars 2026. Prestation couverte par la qualification PASSI (portée « audit d'architecture », depuis juin 2020).*

## Objectif

Vérifier que l'architecture du système d'information (réseau, systèmes, cloud) limite la propagation d'une attaque et protège les ressources critiques.

## Points examinés

1. **Segmentation** : découpage en zones de confiance, cloisonnement des postes, des serveurs, de l'administration, des invités.
2. **Flux** : matrice des flux autorisés entre zones, flux sortants vers internet, flux d'administration.
3. **Exposition** : services exposés sur internet, zones démilitarisées, accès distants (VPN des agents et des prestataires).
4. **Administration** : postes d'administration dédiés, bastion, comptes d'administration séparés (recommandations ANSSI sur l'administration sécurisée des SI).
5. **Cloud** : architecture des abonnements, réseaux virtuels, interconnexions, identités privilégiées.
6. **Sauvegardes** : architecture, copie hors ligne ou immuable, isolement vis-à-vis du domaine.
7. **Journalisation** : sources collectées, centralisation, durée de conservation.

## Déroulement type

| Étape | Durée indicative |
|---|---|
| Collecte des schémas et documents d'architecture | 1 jour |
| Entretiens avec les équipes techniques (2 à 4 entretiens) | 1 à 2 jours |
| Analyse et vérifications par échantillonnage (configurations, extraits de règles) | 3 à 6 jours |
| Rédaction et restitution | 2 à 3 jours |

Charge totale typique : **7 à 12 jours-homme**.

## Référentiels

Recommandations de l'ANSSI (architecture d'un SI sensible, administration sécurisée, interconnexion à internet), référentiels CIS pour le cloud, ISO/IEC 27002 (mesures technologiques).

## Livrables

- Rapport d'audit avec synthèse managériale de 2 pages au plus.
- Schéma d'architecture cible et plan de segmentation par étapes.
- Liste des écarts cotés (critique, majeur, modéré, mineur) avec recommandations.

## Équipe type

Chef de mission : Intervenant G (architecte sécurité, CISSP, CCSP). Appui possible de l'Intervenant B pour les vérifications de configuration.
