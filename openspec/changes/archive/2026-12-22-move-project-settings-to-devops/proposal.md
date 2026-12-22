# Déplacer les réglages des projets dans DevOps — code non attribué

## Pourquoi

La consultation depuis la racine native vérifiée d’un projet prêt fonctionne
sans association Web–Codex. Les réglages des projets rejoignent l’espace DevOps.

## Changements

- Présenter les réglages POSIX et la licence par défaut dans DevOps → Projets.
- Rediriger l’ancienne adresse et mettre à jour les menus Admin et DevOps.
- Retirer les associations et le rattrapage de l’interface des réglages.
- Conserver les données historiques, les API et les permissions existantes.

## Provenance

Le delta reprend la navigation de `add-devops-navigation`,
`add-devops-system-inventory` et `consolidate-administration-appearance`.
Il conserve les critères des réglages issus de
`sync-administration-project-settings`, `align-posix-project-settings-columns`,
`maintain-project-root-posix-permissions` et `configure-project-default-license`.
La gestion Web issue de `automate-web-project-codex-read-access` est retirée.
La voie native de `allow-ready-project-consultation-from-native-root` reste
applicable. Les archives conservent leurs tâches et leurs preuves historiques.
