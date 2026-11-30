## 1. Consolidation ACSP

- [x] 1.1 Spécifier le référentiel du codeur, la validation initiale et la récupération bornée.
- [x] 1.2 Intégrer les clauses pertinentes dans ACSP 0.14 et mettre à jour index, README et CHANGELOG.
- [x] 1.3 Vérifier versions, autonomie, clauses préservées, scénarios, liens, UTF-8/LF et périmètre.
- [x] 1.4 Exécuter la validation globale finale avant archivage.

## Sous-lots normalisés

Code non attribué ; repère provisoire `consolidate-piloted-rules-in-acsp`.
Une unité cohérente couvre 1.1–1.4. Critères : source propriétaire et limites
claires, autonomie préservée, contrôles réussis. Aucun prérequis produit externe.
État : VALIDÉ, 11 novembre 2026 ; 18 contrôles documentaires,
OpenSpec strict 10/10 et git diff --check réussis avant archivage. Aucun code ni identifiant SL inventé.

## Preuves de validation

18 contrôles Python standard réussis : versions, résolution, délégation bornée,
validation initiale, autonomie, absence d'auto-validation, Git distinct,
effets incertains, travaux indépendants, source CAB, statistiques, préservation
par empreinte des autres prompts/cadrages et des deux changes actifs,
UTF-8/LF, liens, blocs et trois exigences ciblées.
`openspec validate --all --strict --no-interactive` : 10 réussites, aucun échec.
`git diff --check` : code 0. Aucun prompt piloté exécuté par ces contrôles.
