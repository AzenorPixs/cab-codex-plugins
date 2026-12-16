# Tâches

## 1. Configuration du projet

- [x] 1.1 Valider, enregistrer et projeter `PROJECT_LICENCE` par le parcours existant. Résoudre le défaut lors de la lecture du projet.
- [x] 1.2 Afficher les licences après l’État et partager l’overview plein écran du catalogue. Ajouter le champ multisélection sur la ligne de `PROJECT_PATH`.

## 2. Qualification

- [x] 2.1 Vérifier les choix multiples, le refus d’une licence inconnue, l’héritage et la persistance.
- [x] 2.2 Vérifier le positionnement, l’ouverture et la fermeture de l’overview et la disposition de l’éditeur sur écran étroit.
- [x] 2.3 Vérifier le change OpenSpec et mettre à jour la documentation applicable.

## Contrôles

- TypeScript et trois tests Python réussis dans l’atelier CAB. Reçus `STAGE-1198-11-interface-types` et `STAGE-1198-11-regles-licence-projet`.
- Chromium à 1 280 et 500 px sur les composants du worktree avec réponses API contrôlées. Affichage après État, texte pleine page, retour du focus, catalogue et sélection multiple validés. Reçu `licence-browser-03`.
- `openspec validate configure-project-licence --strict` réussi.
- Le README et la carte de développement décrivent le parcours. PROJECT.md et TECHNICAL.md couvrent déjà la projection publique et l’autorité d’édition. BUILD.md et DEVOPS.md restent applicables aux outils, à la construction et au catalogue existants.
