# Tâches

## 1. Contrat et implémentation

- [x] 1.1 Aligner les deux points d’entrée sur le contrôle natif de racine exacte et READY.
- [x] 1.2 Mettre à jour la documentation et conserver les autres contrôles d’autorisation.

## 2. Qualification

- [x] 2.1 Qualifier le CLI DOP et le MCP pour projets historiques et nouveaux, avec et sans rattachement, ainsi que les refus de contexte, d’authentification et d’état.
- [x] 2.2 Vérifier l’absence de création d’association, de droit et de rattachement et le maintien des refus de RUN et de modification.
- [x] 2.3 Vérifier OpenSpec et la cohérence documentaire.

## Sous-lots

- `allow-ready-project-consultation-from-native-root-SL01`, code non attribué. Contrat et implémentation, tâches 1.1 à 1.2.
- `allow-ready-project-consultation-from-native-root-SL02`, code non attribué. Qualification, tâches 2.1 à 2.3. Dépend du premier sous-lot.

Les preuves historiques des deux changes sources documentent les anciens parcours. Les critères modifiés sont à requalifier sur ce RUN.

La recette CAB 2318 a exécuté quatre tests CLI/MCP sur des projets et profils de test, dont les refus de RUN et de modification, et l’absence de création d’autorisations. Le reçu CAB 2319 valide strictement le change OpenSpec. La compilation des trois fichiers Python modifiés a réussi. Le retest sur OpenIDM dépend de la publication et de l’installation.
