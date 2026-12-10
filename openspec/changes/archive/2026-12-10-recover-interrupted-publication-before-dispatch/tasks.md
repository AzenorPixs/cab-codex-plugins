## reprise-publication — code non attribué

- [x] 1. Spécifier le constat et la reprise d’une livraison durable sans effet.
- [x] 2. Implémenter l’inspection, la réconciliation protégée et les indications de reprise.
- [x] 3. Qualifier les cas sans effet, les écarts, l’idempotence et l’exposition au LLM.

### Preuves de qualification

Le reçu `STAGE-1101-9-recovery-before-dispatch` atteste la recette en atelier
pour GIT et NV. Les fixtures vérifient le worker encore observé, les références
divergentes, une étape déjà engagée, les retours aux passages 7 et 10 et la
réconciliation idempotente. Aucun effet de publication n’est exécuté par la
réconciliation. Le prévol de l’instance active sur le reçu 434 reste en
lecture seule avant la décision d’amorçage.
