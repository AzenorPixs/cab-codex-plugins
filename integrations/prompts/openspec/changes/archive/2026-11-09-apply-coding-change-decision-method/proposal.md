# Méthode de décision pour les changes et leurs dépendances

Code de lot : non attribué ; attribution ultérieure par ACL, sans lancement automatique.

## Why

La sélection distingue déjà réalisation locale et intégration, mais le classement
ne sépare pas assez les prérequis actuels des dépendances futures. ACSP conserve
une clôture systématique incompatible avec les décisions terminales de ses parents.

## What Changes

- Centraliser dans SCM une fiche courte par candidat, réutilisée par les prompts concernés.
- Comparer les prérequis des opérations accessibles, les dépendances de finalisation
  et les risques de reprise séparément, sans score arbitraire.
- Justifier les contrats utilisables et expliciter les relations sans prérequis
  dans le périmètre courant, sans fabriquer une obligation future.
- Faire dépendre les décisions terminales et la classification formelle d'ACSP
  de son prompt parent ; préserver les autonomies SCM, ISM et CISM.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `coding-session-coordination`: méthode de décision, contrats et autorité du parent.

## Impact

Prompts : SCM/SCMP, CISM/CISMP, ISM/ISMP, ACSP, SPCM/SPCMP, ACL et RDB.
Documents : INDEX, PROJECT, TECHNICAL, BUILD, README, CHANGELOG,
DEVELOPMENT_MAP et openspec/BATCH_CODES, plus le canon après archivage.
Un seul change, ses artefacts et son rapport SGS individuel. DELTA global limité
au contrat existant, sans reconstruction. Livraison SCM DIU cible 1.0.13.
Aucune modification des deux changes actifs préexistants ni des autres archives,
aucune propagation consommateur, dépendance, infrastructure ou intégration CAB.
