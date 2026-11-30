# CAB obligatoire pour les sept prompts de codage

## Why
SCM/CISM raccordent seulement les sessions directes Codex ; ISM ne prévoit pas
ce démarrage, et les prompts pilotés peuvent choisir un autre protocole. Cette
variabilité ne satisfait pas la demande développeur de CAB systématique sur
tout projet, avec autonomie complète des codeurs.

## What Changes
- Imposer le contrat CAB distribué aux sept prompts, dans leur mode propre.
- Exiger des identités réelles et un rattachement effectif avant le codage ;
  traiter une capacité essentielle absente comme exception sans repli hors CAB.
- Préserver autonomie des réalisations/tests/coordination, préparation des choix
  avant codage, exceptions bornées et revue finale pour les sessions pilotées.
- Centraliser la règle dans SESSION_COORDINATION1.4 sans recopier le runtime CAB.
- Incrémenter les versions propres existantes et attribuer une première version
  explicite1.0.20 aux quatre prompts jusque-là non numérotés.

## Impact
Projet prompts uniquement : sept prompts, index, référence commune, cadrages,
README, changelog et spécifications concernées. Livraison DIU1.0.20 autorisée.
DEVOPS préexistant inclus sans régénération par cette session. Les autres prompts
restent sous leur contrat ; aucune propagation vers les copies consommatrices,
aucune modification de CAB ni migration implicite des sessions actives.
Code de lot non attribué ; pas de création de code ou de lot ACL.
