# Tâches

- [x] Afficher sur DEVOPS.md le résultat de la régénération, accessible au clavier et aux lecteurs d’écran.
- [x] Actualiser le SHA-256 dans un onglet masqué sans navigation ni rechargement.
- [x] Qualifier le build, OpenSpec et la recette Chromium.

## Preuves

- CAB 3026 valide le canon OpenSpec avec trois avertissements historiques. Le delta a passé la validation stricte.
- CAB 3023 et 3024 valident TypeScript et Vite.
- CAB 3025 vérifie la confirmation dans Chromium et le changement de SHA-256 pendant que l’onglet du catalogue reste masqué, sans rechargement. L’API est simulée dans l’atelier.
