## Réalisation

- [x] 1. Inclure le titre source au début du panneau en lecture seule des sections des modèles.
- [x] 2. Vérifier le lecteur et l’éditeur Actions sur Chromium et Firefox, puis valider OpenSpec.

## Sous-lots normalisés

- `show-template-section-headings` · code non attribué · Tâches 1 et 2. Prérequis : lecteur des modèles distribués. Contrôles : titres aux niveaux parent et enfant, blocs de `.gitignore`, régression Actions et validation OpenSpec. État au 3 décembre 2026 : validé.

Reçu CAB `STAGE-1003-7-templates-browser` : TypeScript, Vite, Chromium et Firefox. Les assertions locales sur les titres source, le bloc de commentaires de `.gitignore` et le corps de l’éditeur Actions ont également réussi dans les deux navigateurs. OpenSpec strict a validé le change.

## Reprise partielle

Le titre source des sections de CODING_RULES.md et la régression de l’éditeur Actions des tâches 1 et 2 sont requalifiés dans [configure-coding-rules-publication-variables](../2026-12-14-configure-coding-rules-publication-variables/). Les autres modèles, le bloc gitignore et le reçu historique restent dans cette archive.
