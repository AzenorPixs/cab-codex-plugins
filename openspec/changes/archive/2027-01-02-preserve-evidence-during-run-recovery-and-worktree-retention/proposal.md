## Why

Une livraison scellée et une installation vérifiée peuvent permettre la reprise d'un RUN bloqué même lorsque le CABU a été exécuté manuellement. CAB doit aussi enregistrer l'archivage explicite d'une session dont la copie Git est conservée. Dans le parcours de reprise, un rattachement de livraison instantané peut actuellement masquer le coût de la validation humaine ou agent qui suit.

## What Changes

- Réutiliser la preuve d'installation CABU concordante et reprendre le RUN d'origine sur ses preuves, en conservant les refus et écritures historiques.
- Autoriser l'archivage explicite avec conservation attestée du worktree, de son rattachement et de sa branche.
- Distinguer le rattachement de la livraison de la fenêtre du passage Publication pour mesurer les tokens et leur coût.
- Réconcilier la projection des coûts lorsque les ouvertures et validations historiques fournissent des bornes certaines.

## Impact

Ce change complète les contrats de reprise après livraison, de retrait différé et de télémétrie. Il s'appuie sur les reçus CAB existants et conserve les archives précédentes.
