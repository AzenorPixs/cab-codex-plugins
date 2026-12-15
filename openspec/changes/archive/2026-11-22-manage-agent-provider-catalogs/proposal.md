# Administrer les fournisseurs et les modèles des agents

## Pourquoi

Les rappels d’inactivité relèvent de l’administration des agents. CAB doit aussi offrir un accès commun aux clés et aux catalogues des fournisseurs.

## Changements

- Déplacer les rappels d’inactivité vers Administration → Agents.
- Ajouter les pages Clés API, Fournisseurs et Modèles au menu Agents.
- Stocker les clés chiffrées au TPM et les catalogues en PostgreSQL.
- Actualiser les listes fournisseurs et enrichir leurs modèles depuis models.dev.


## Reprise partielle

Le change `edit-stored-agent-api-keys` réutilise le chiffrement TPM et le contrôle administrateur de la tâche de données pour la consultation individuelle et le remplacement. L’ajout, la suppression, la navigation et les catalogues restent couverts par cette archive.
