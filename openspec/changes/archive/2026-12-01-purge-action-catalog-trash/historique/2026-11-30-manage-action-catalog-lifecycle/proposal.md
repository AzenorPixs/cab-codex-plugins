## Why

Le développeur doit disposer d’un cycle de vie explicite des prompts et mandats et d’un seul parcours d’export. Les deux familles reprennent un versionnement homogène.

## What Changes

- Réinitialiser les versions des prompts et mandats à 0.0.1 et utiliser le format x.y.z.
- Séparer les listes actives et inactives et rendre la suppression confirmée réversible depuis la corbeille.
- Exporter les deux familles depuis /actions/export avec aperçu avant application.
