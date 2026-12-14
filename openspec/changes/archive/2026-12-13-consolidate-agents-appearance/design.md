## Provenance

| Archive | Règles reprises | Preuves conservées |
| --- | --- | --- |
| `2026-11-12-finalize-debian-installation-cabu` | Cartes côte à côte, adaptation à la largeur et présentation des états | Exigence « Blocs Agents et états observés », tâche 4 et rapport SGS |
| `2026-11-13-correct-agent-routing-and-connections` | Entrée Agents dans le bandeau et présentation distincte des trois agents | Exigence « Agents distincts au menu horizontal », tâche 3 et rapport SGS |
| `2026-11-14-add-agents-sidebar-postgresql` | Colonne des agents et accès aux fiches | Exigence « Catalogue et navigation des agents », sous-lot catalogue et navigation, rapport SGS |

Les archives conservent leurs périmètres respectifs d’installation et de mise à jour, de routage et de transports MCP, puis de catalogue PostgreSQL. L’ordre courant Codex, Codex CLI et OpenCode vient du canon et de la navigation du portail.

## Réalisation

Le composant `Agents` de `frontend/src/Administration.tsx` rend son titre sur une fiche et dans Administration Agents. Le menu latéral et les cartes restent les repères de l’accueil. Les styles existants gouvernent l’adaptation des cartes à la largeur.

Le témoin HTTP du portail actif rattache la recette à la génération TED. La revue sur cette génération précède le report de la source.
