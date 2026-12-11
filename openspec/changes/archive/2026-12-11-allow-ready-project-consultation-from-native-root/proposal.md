# Consultation des projets prêts depuis leur racine native — code non attribué

## Why

Un profil Codex authentifié peut être empêché de résoudre DOP et de lire le projet via MCP depuis un chat ouvert à la bonne racine. OpenIDM est un exemple de projet historique READY sans créateur Web vérifié ni droit de consultation attribué au profil.

## What Changes

- Fonder DOP et `project_read` sur l’authentification CAB, l’état READY et la racine canonique vérifiée du chat natif.
- Appliquer la même règle aux profils rattachés ou non et aux projets historiques ou nouvellement créés.
- Conserver les contrôles d’exécution, de modification et de livraison, ainsi que l’historique des associations et des droits administratifs.

## Impact

La capacité `prompt-dispatch-cab` évolue. Les archives `authorize-codex-project-prompt-access` et `automate-web-project-codex-read-access` conservent leurs preuves historiques.
