## Réalisation

- [x] 1.1 Prouver la conservation du journal et des écritures indexées dans une livraison cumulée.
- [x] 1.2 Vérifier les fusions, les conflits, les modes et le refus lorsque la preuve de livraison manque.

## Preuves de revue

- La fusion Git sans modification de l’index a réussi dans `extend-closed-native-merge-precheck`.
- Les sept contrôles de rapprochement et de refus de `STAGE-1166-7-preuve-index` ont réussi.
- Le contrôle `STAGE-1166-7-openspec-validation` a validé le change en strict. Le canon conserve son avertissement préexistant.
- Une lecture du cas réel confirme la conservation du journal, du canon et du module. La restitution sera prouvée après activation.
