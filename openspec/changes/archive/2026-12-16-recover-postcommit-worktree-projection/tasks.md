# Tâches

- [x] 1. Reconnaître la preuve de projection locale retenue et vérifier la disponibilité réelle des chemins avant d’admettre le même reçu.
- [x] 2. Réexécuter la seule projection nécessaire sur le commit attesté et conserver les preuves en cas de nouveau blocage.
- [x] 3. Qualifier la reprise, les refus et l’idempotence. Vérifier la non-régression de la reprise sur interruption du worker.
- [x] 4. Vérifier le delta OpenSpec et la documentation avant archivage.

## Preuves de qualification

- `STAGE-1190-12-reprise-postcommit`. Neuf contrôles Git et PostgreSQL en atelier, avec vérification de la projection, du refus des changements de références et de chemins, de la non-régression historique et du reçu unique en concurrence.
- `STAGE-1190-12-openspec`. Validation stricte du delta.
- Le reçu déclarant 514 reste la preuve de reproduction. La recette utilise des dépôts et une base isolés. Le résultat réel relève d’une activation vérifiée et de la reprise du reçu d’origine.

La carte et la spécification décrivent le nouveau scénario. La commande administrative et les procédures de construction sont identiques. La documentation technique de ce change décrit la frontière de reprise.

## Extension au retrait du worktree

- [x] 5. Vérifier les rapports intégrés sur preuves de commit. Préserver une édition locale et reprendre le même reçu partiel avant le premier envoi.
- Reçu `STAGE-1190-21-reprise-postcommit`. Dix tests réussis, dont le contrôle réel du worktree avec deux rapports et la protection d’une édition locale.
- Reçu `STAGE-1190-21-openspec`. Canon et archive validés. L’avertissement de longueur concerne une exigence préexistante.
- Reçu `STAGE-1190-27-reprise-postcommit`. Onze tests réussis, avec conservation du passage terminal et rattachement des effets restants à une nouvelle observation.
