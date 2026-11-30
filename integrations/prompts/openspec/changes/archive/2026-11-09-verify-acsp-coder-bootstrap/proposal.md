# Garantir le cadrage ACSP du codeur avant le premier mandat métier

## Why

CISMP et ISMP supposent que le développeur a déjà fourni `PROMPTS/ACSP.md`.
Cette hypothèse ne garantit ni transmission par l'orchestrateur, ni résolution
du chemin depuis DEVOPS.md, ni vérification du chargement intégral. ACSP confie
pourtant sa transmission au démarrage à l'orchestrateur.

## What Changes

- Résoudre ACSP depuis le dossier et l'index des prompts de DEVOPS.md du projet.
- Faire transmettre intégralement le contenu courant par l'orchestrateur,
  après les préconditions du protocole et avant tout mandat métier du codeur.
- Vérifier le chargement sur des traces corrélées à la session, la version et
  l'empreinte source ; une simple déclaration ou un chemin seul ne suffit pas.
- Répéter le cadrage pour une nouvelle session codeur et le revalider à la
  reprise ou après modification ; suivre son application dans les mandats.
- Incrémenter CISMP 0.7 vers 0.8, ISMP 0.6 vers 0.7 et le projet 1.0.11
  vers 1.0.12, avec suivi, contrôles, archivage et rapport statistique.

## Capabilities

### Modified Capabilities
- `coding-session-coordination` : cadrage obligatoire du codeur par ACSP dans
  CISMP et ISMP, preuve avant travail métier et contrôle de continuité.

## Impact

CISMP.md et ISMP.md, index, cadrages concernés, README, CHANGELOG et suivi de
ce seul change. ACSP, les prompts directs et les autres variantes restent
inchangés. Le protocole du projet conserve le choix des mécanismes techniques,
préconditions et permissions ; aucun transport ou composant CAB n'est modifié.
Code non attribué ; attribution ultérieure par ACL.
