# Distribuer les modèles de projet

## Pourquoi

Le paquet Debian de CAB fournit les corpus des prompts et des mandats. Il doit aussi fournir les quatre modèles de référence du projet `template`.

## Quoi

- Intégrer `AGENTS.md`, `CODING_RULES.md`, `DEVOPS.md` et `.gitignore` dans `integrations/templates/`.
- Installer ce répertoire dans `/usr/share/cab/templates/` avec la recette Debian existante.

## Impact

Capacité concernée : `system-platform`. Le catalogue Actions et ses copies actives continuent de gérer les prompts et les mandats. Les archives `add-action-catalog` et `prepare-verify-cab-debian-payload` conservent leurs exigences et preuves historiques.
