## 1. Reprise

- [x] 1.1 Reconnaître la projection Git NV retenue sur des préimages locales sous les protections du reçu courant.
- [x] 1.2 Réutiliser la vérification de la fusion, les sauvegardes durables et la poursuite idempotente après le commit.

## 2. Qualification

- [x] 2.1 Qualifier le scénario Git NV et ses refus sur un dépôt isolé.
- [x] 2.2 Vérifier le parcours versionné existant et la conformité du delta OpenSpec.

### Preuves

- `STAGE-1272-11-preimage-recovery` valide OpenSpec strict et six tests sur dépôt Git isolé. Les cas couvrent la reprise Git NV, l’idempotence après réponse perdue, un recouvrement local qualifié, le refus d’un fichier divergent et le parcours versionné existant.
- L’aperçu en lecture seule du reçu déclarant 589 confirme le commit `c61fa1bfabfa7ae75c6ef6ab32573feb356a090f`, les trois préimages et les références `main` de Forgejo et GitHub. Aucun effet de publication n’a été émis par cet aperçu.
