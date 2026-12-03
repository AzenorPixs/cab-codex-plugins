# Afficher les titres dans le lecteur des modèles

## Why

Le corps du lecteur retire le titre de la section sélectionnée, ce qui fait perdre son contexte lors de la lecture ou de la copie.

## What Changes

- Afficher la ligne de titre source au début du corps de chaque section Markdown.
- Inclure le titre de bloc de commentaires et ses délimiteurs dans les sections de `.gitignore`.

## Impact

Le changement concerne le lecteur en lecture seule des quatre modèles distribués. Le découpage et l’édition des prompts Actions conservent leurs plages actuelles.
