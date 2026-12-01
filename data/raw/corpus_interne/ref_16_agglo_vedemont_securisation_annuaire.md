> **Document fictif**, généré pour reproduire le cas réel. L'entreprise, les clients, les personnes et les chiffres sont inventés.

# Référence — Sécurisation de l'annuaire et de la messagerie en ligne d'une communauté d'agglomération (Vèdemont)

*Fiche rédigée en novembre 2025 pour une réponse à appel d'offres, à partir du dossier de mission.*

## En bref

- **Client :** Communauté d'agglomération de Vèdemont (client fictif), environ 1 450 agents.
- **Mission :** audit de configuration de l'annuaire Active Directory et de l'environnement Microsoft 365 / Entra ID, complété par une revue de l'architecture réseau et des pare-feu. Prestation réalisée sous qualification PASSI.
- **Dates :** de mai à juillet 2025 (fin le 11 juillet 2025).
- **Budget :** 38 900 € HT, soit 34 jours de travail.
- **Intervenants :** Intervenant B, auditeur technique, chef de mission ; Intervenant G, architecte sécurité.

## Ce que nous avons fait

Le client s'inquiétait de la compromission récente d'une commune proche. Nous avons analysé ses deux domaines Active Directory (environ 1 700 comptes) avec PingCastle et BloodHound, examiné un par un les 214 comptes à privilèges, contrôlé 63 paramètres de son tenant Microsoft 365 et passé en revue les 1 180 règles de ses 4 pare-feu. Nous avons enfin proposé un découpage du réseau en 5 zones de confiance.

## Ce que le client a obtenu

- Un niveau de risque PingCastle passé de 78 à 12 sur 100 en quelques mois.
- Une quarantaine de chemins d'attaque vers les comptes d'administration du domaine supprimés (2 subsistent).
- Près de 4 règles de pare-feu sur 10 nettoyées.
- La double authentification étendue à la quasi-totalité des comptes (98 %).
