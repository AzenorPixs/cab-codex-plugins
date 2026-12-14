## Why

Une publication peut rester bloquée avant le commit alors que son index et son brouillon sont récupérables, ou après la vérification des artefacts alors que seul le retrait de l’index reste à effectuer.

## What Changes

- Réconcilier un index privé ouvert dans le même RUN sur une tête Git attestée.
- Recalculer le plan du journal à partir de l’historique publié tout en conservant le brouillon vérifié.
- Continuer le retrait ou l’attestation de la livraison lorsque les effets précédents sont prouvés.

## Impact

Les exigences existantes de `git-delivery-recovery` et de `publication-cycle` sont étendues. Les mandats du RUN déterminent le périmètre et la copie d’écriture.
