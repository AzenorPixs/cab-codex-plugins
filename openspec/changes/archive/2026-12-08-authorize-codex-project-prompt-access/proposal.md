## Why

Permettre à un compte Codex autorisé de résoudre les prompts CAB et de consulter
les métadonnées d’un projet créé dans CAB depuis un chat ouvert à sa racine.

## What Changes

- Enregistrer et révoquer une autorisation de lecture par compte CAB authentifié et par projet.
- Vérifier le contexte natif de l’appel et refuser les projets inconnus, hors périmètre ou hors `READY`.
- Qualifier la résolution de DOP et la lecture du projet via MCP sans ouvrir de RUN DOP.
