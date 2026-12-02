## Réalisation

- [x] 1. Conditionner le Nettoyage et la publication à un reçu de retrait et de recalcul vérifiés.
- [x] 2. Vérifier la reprise de toutes les tâches validées au moment du retrait et les preuves de plusieurs remplacements.
- [x] 3. Exclure les admissions concurrentes de SGS et réconcilier sur preuve les refus historiques avant effet.
- [x] 4. Qualifier PostgreSQL, OpenSpec et les parcours historiques applicables.

## Preuves

- La recette PostgreSQL couvre l’étape 10, deux remplacements, une tâche
  validée tardivement, l’exclusion d’une admission SGS concurrente et la
  réconciliation d’un reçu historique avant envoi au processus disque.
- Les dix scénarios PostgreSQL ont réussi. Les deux canons et le change
  OpenSpec ont passé la validation stricte.
- La lecture réelle du reçu Export a confirmé l’empreinte de l’archive
  d’origine, les tâches reprises, les opérations et le commit publié
  du remplacement. Cette lecture ne déclenche aucun retrait.
