## Why

Une livraison GIT ou CICD depuis une copie privée peut avancer la branche et l’index commun alors que la copie principale conserve des fichiers antérieurs au commit. Une clôture réussie dans cet état laisse apparaître des différences inverses qui peuvent être republiées par erreur.

## What Changes

- Réconcilier dans la copie principale les chemins source attribués au RUN sur les préimages du commit publié.
- Empêcher la clôture tant que ces chemins ou l’index commun présentent un écart imputable au RUN.
- Reprendre le dernier report sur le même reçu, en préservant les travaux extérieurs et les rapports gérés par CAB.

## Impact

Les exigences existantes de `git-delivery-recovery` et de `publication-cycle` sont étendues. Le reçu 477 sert de cas de non-régression.
