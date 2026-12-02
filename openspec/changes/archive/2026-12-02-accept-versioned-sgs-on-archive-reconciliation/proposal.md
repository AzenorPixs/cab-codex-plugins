# Accepter le rapport SGS versionné pendant la réconciliation

## Why

Une livraison ultérieure peut versionner le rapport SGS de clôture d’un
remplacement sans modifier le contenu livré de son archive. La réconciliation
du reçu Export refuse actuellement cette différence pourtant attestée.

## Rapport OpenSpec

Aucun change actif ne couvre ce correctif. L’archive
`verify-archive-retirement-at-cleanup` couvre le contrôle des tâches et de
leurs preuves, la concurrence SGS et l’étape 10. Elle reste la provenance
de ces travaux. Le delta cible uniquement la réconciliation du rapport de
clôture. Le retrait historique Export restera limité au reçu déjà approuvé.

## What Changes

Comparer tous les fichiers du remplacement au commit livré. Admettre comme
seule différence admissible son `STATISTICS.md` à la racine, quand SGS atteste
le contenu, indépendamment de son état dans Git.
