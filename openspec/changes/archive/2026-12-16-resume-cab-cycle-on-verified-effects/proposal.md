# Reprendre le cycle CAB sur les effets vérifiés

## Why

Les RUN du catalogue de licences et de la licence par défaut ont subi des blocages propagés depuis une lecture MCP, un retrait de worktree, la reprise des écritures Git et des contrôles devenus obsolètes pour des raisons documentaires.

## What Changes

Annuler les lectures MCP reconnues et expirées sans réémettre leurs appels, ainsi que réduire le verrouillage lors du rattachement. Différer le retrait sur refus local attesté quand les preuves de publication concordent. Réutiliser les contrôles selon leurs entrées déclarées et reconstruire une entrée unique du journal depuis l’historique attesté.

Les archives de reprise de projection, de retrait versionné et d’index ouvert conservent leurs exigences et leurs preuves.
