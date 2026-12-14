## Why

Une divergence dans le candidat CICDF peut terminer la Publication avant le commit avec un code générique et aucune action de reprise. Le RUN qualifié doit pouvoir diagnostiquer et réconcilier ce refus sans perdre son index ni rejouer un effet incertain.

## What Changes

- Conserver les chemins concernés, les preuves Git et la provenance dans le diagnostic de publication.
- Classer les concordances, les rapprochements textuels compatibles et les conflits nécessitant une décision.
- Rendre les suites admissibles au LLM via le parcours de reprise du même RUN.

## Impact

Les exigences existantes de `git-delivery-recovery` couvrent la préparation et la reprise de Publication. Le RUN SCM/SCMP refusé en Publication fournit le cas de reprise historique.
