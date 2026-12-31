## 1. Transfert vérifié

- [x] 1.1 Vérifier l’annulation de prévol, le lien du successeur, la copie Git et les protections avant transfert de propriété.
- [x] 1.2 Valider le transfert TED et direct, l’idempotence, la concurrence et les refus sur preuves divergentes.
- [x] 1.3 Vérifier OpenSpec et la cohérence du cadrage avant archivage.

## Preuves

- Régression du transfert et du retrait, neuf tests PostgreSQL et Git isolés, contrôle CAB `STAGE-1341-7-worktree-transfer-regressions`.
- OpenSpec strict, contrôle CAB `STAGE-1341-7-worktree-transfer-openspec`.
- Syntaxe Python et Bash, reçu CAB 3958.
