# Réalisation

- [x] 1. Spécifier et implémenter l’aperçu de reprise après commit.
- [x] 2. Conditionner la continuation au reçu d’interruption, aux preuves d’état et à une demande administrative idempotente.
- [x] 3. Qualifier les refus, la reprise sur preuve et le delta OpenSpec.

## Preuves

- `STAGE-1122-7-recovery`. Vérification du commit, refus de divergences et d’étapes aval émises.
- `POSTCOMMIT-PG-ADMISSION`. PostgreSQL 17 isolé. Aperçu sans effet, refus sur données divergentes, admission idempotente et un seul worker lancé. Le commit et l’événement d’interruption sont conservés.
- `STAGE-1122-7-spec`. Deltas OpenSpec validés en mode strict.
- Aperçu réel en lecture seule sur le reçu 454. Reçu d’interruption 55681, effet de commit 1224 et concordance des branches sur Forgejo et GitHub.
