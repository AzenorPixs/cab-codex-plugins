## 1. Réalisation

- [x] 1.1 Filtrer le registre paginé par groupe d’états et préserver le contrat des appels sans filtre.
- [x] 1.2 Afficher les onglets et actualiser les résultats après un changement d’état.
- [x] 1.3 Documenter le comportement dans le README et la cartographie.

## 2. Vérification

- [x] 2.1 Vérifier le classement, le filtrage, la recherche et la pagination.
- [x] 2.2 Vérifier la navigation et l’actualisation des onglets dans le navigateur.

Le 6 décembre 2026, CAB a validé le registre Django sur des données
isolées et le contrôle TypeScript (reçus `STAGE-1032-8-service-incidents`
et `STAGE-1032-8-types-incidents`). Le build Vite et le parcours Chromium
valident la recherche, la pagination, le clavier et le changement de groupe
sur signal Electric simulé (`incident-tabs-browser-chromium`). Firefox
valide la navigation et le classement (`incident-tabs-browser-firefox-navigation-only`).
La transition automatique n’a pas été reproduite dans le banc Firefox.
