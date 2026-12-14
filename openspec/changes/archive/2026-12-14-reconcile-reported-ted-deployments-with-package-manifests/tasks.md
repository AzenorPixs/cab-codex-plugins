## Qualification et réconciliation

- [x] 1.1 Distinguer une génération TED reportée et vérifiable d'une dérive non attribuable avant un nouveau prévol.
- [x] 1.2 Contrôler les charges utiles réellement installées avant la finalisation CABU.
- [x] 1.3 Vérifier le paquet conforme, la génération reportée, la dérive, les preuves incomplètes et le lien avec les sources reportées.

## Preuves de revue

- Recette CAB `STAGE-1163-11-reconciliation-deployment` : six tests réussis, y compris le cas de la migration dans une génération reportée et le refus lorsque cette preuve diverge.
- Validation CAB `STAGE-1163-11-openspec-validation` : change et autonomie stricts. Les quatre avertissements de system-platform sont identiques à la référence.
- Les reçus CICDF et CABU et le contrôle de la migration sur le service actif relèvent des étapes de livraison et d’activation.
