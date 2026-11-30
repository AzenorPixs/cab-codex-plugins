# Limiter les blocages aux travaux consommateurs de la dépendance

## Why

Les sessions invoquent trop largement une dépendance non satisfaite pour
écarter un change ou arrêter sa réalisation. Le contrat actuel permet les
unités indépendantes, mais ne rend pas assez explicite le développement
sur contrat validé lorsque seule l'intégration nécessite le fournisseur réel.

## What Changes

- Qualifier le besoin par opération, tâche et phase, avec preuves et critères.
- Permettre la réalisation et les tests locaux sur contrat validé, sans
  prétendre intégrer ou qualifier le fournisseur absent.
- Examiner les parties réalisables et les prérequis internes avant un blocage
  global ; préserver les critères, permissions, réservations et décisions métier.
- Aligner sélection, implémentation, cartographie et réévaluation ; incrémenter
  chaque prompt modifié et préparer la livraison du projet de 1.0.8 à 1.0.9.

## Capabilities

### Modified Capabilities
- `coding-session-coordination` : portée opérationnelle des dépendances et
  preuve d'épuisement du travail réalisable, en direct et en pilotage.

## Impact

SCM/SCMP, CISM/CISMP, ISM/ISMP, SPCM/SPCMP, ACSP, ACL et RDB ; INDEX,
cadrages concernés, README, CHANGELOG, carte et registre pour ce seul change.
Les changes préexistants et leurs tâches restent préservés. Aucun changement
du protocole CAB ni propagation vers les consommateurs. Code non attribué ;
attribution ultérieure par ACL. Archivage et statistiques inclus après validation.
