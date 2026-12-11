## Réalisation

- [x] 1. Relier le prévol TED à la configuration de l’adaptateur Web et à la preuve de la version servie.
- [x] 2. Déployer atomiquement les ressources vérifiées et protéger leur restauration en cas d’échec ou d’incertitude.
- [x] 3. Conditionner la revue et le report à la recette de la même révision active. Distribuer l’adaptateur CAB.
- [x] 4. Qualifier CAB et un consommateur indépendant. Vérifier la réussite, la restauration, la dérive concurrente et l’absence de report sur un effet indéterminé.

## Vérifications

- OpenSpec strict a validé le delta. Reçu `STAGE-1115-12-openspec-ted-web`.
- Quatre essais en atelier ont vérifié le témoin CAB, un service indépendant,
  la bascule et la restauration, le refus sur dérive et l’exclusion des
  ressources privées ou des liens. Reçu `STAGE-1115-12-active-web`.
- La mise en service du paquet sur l’hôte dépend des reçus CICDF et CABU.
