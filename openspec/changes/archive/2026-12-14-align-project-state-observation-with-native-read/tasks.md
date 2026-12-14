# Tâches

## 1. Contrat et correctif

- [x] 1.1 Aligner l’observation CLI et MCP et documenter la consultation native.

## 2. Qualification

- [x] 2.1 Vérifier l’observation, ses refus, la réponse et `include_lower`.
- [x] 2.2 Vérifier DOP, `project.read` et les refus des opérations à effet.
- [x] 2.3 Vérifier OpenSpec et la cohérence documentaire.

La recette CAB `NATIVE-STATE-TARGETED-01` exécute dix tests dans l’atelier
du RUN avec une base SQLite en mémoire, une source native de test et un
connecteur simulé à la frontière système. `NATIVE-STATE-COMPILE-01` compile
les modules modifiés et la recette. Le delta OpenSpec passe la validation
stricte. La recette sur le vrai chat `popenidm` dépend de l’activation du
paquet publié.
