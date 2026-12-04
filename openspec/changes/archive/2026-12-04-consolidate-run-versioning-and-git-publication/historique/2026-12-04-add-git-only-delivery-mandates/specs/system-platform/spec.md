## ADDED Requirements

### Requirement: Publication Git du change ou du projet

Les mandats GIT et GITF MUST utiliser les contrôles, reçus et étapes Git de
CICD et CICDF, respectivement. Ils MUST exclure tout build, publication ou
vérification d'artefact. CAB MUST refuser un contrat de publication
incompatible avant effet Git.

#### Scenario: GITF sur un projet avec construction activée
- **WHEN** GITF est invoqué sur un projet configuré pour Debian ou Docker
- **THEN** CAB publie les fichiers admissibles du projet avec les contrôles Git et ne lance aucun effet d'artefact.

### Requirement: Publication Git avec version conservée

GIT et GITF MUST respecter NV. Lorsque NV s'applique, CAB MUST conserver
la version courante, publier la branche sans créer ni déplacer de tag,
et attester la publication par le commit vérifié sur les forges.

#### Scenario: GIT avec NV
- **WHEN** un change porte GIT et NV et possède un numéro courant
- **THEN** CAB publie le commit du change et conserve le numéro et les tags locaux et distants.

#### Scenario: GITF avec NV sans premier numéro
- **WHEN** un projet configuré sans version porte GITF et NV
- **THEN** CAB publie la branche sans initialiser de numéro et conserve le reçu de livraison.
