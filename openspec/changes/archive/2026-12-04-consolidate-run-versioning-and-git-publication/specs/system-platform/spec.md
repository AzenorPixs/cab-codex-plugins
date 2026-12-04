## MODIFIED Requirements

### Requirement: Versionnage du RUN selon les mandats

CAB MUST versionner par défaut toute session de codage. NV MUST conserver le
numéro courant à l’étape Versionning, bloquer les changements de version et de
tag et permettre un commit local explicitement autorisé. CICD et CICDF MUST
neutraliser NV dans le même RUN. Le choix valide du développeur MUST primer.
GIT et GITF MUST respecter NV. Sous NV, CAB MUST publier la branche sans créer
ni déplacer de tag et attester le commit vérifié sur les forges.

#### Scenario: RUN NV avec commit autorisé
- **WHEN** la version courante est 2.9.4.7 et que NV est le seul mandat qui traite du versionnage
- **THEN** l’étape Versionning consigne la conservation de 2.9.4.7 et le commit autorisé laisse le numéro et les tags intacts.

#### Scenario: Mandat de livraison et NV
- **WHEN** NV est associé à CICD ou CICDF
- **THEN** CAB applique le parcours de versionnage du mandat de livraison et les contrôles de sélection usuels.

#### Scenario: Projet sans version initiale
- **WHEN** la session porte NV et que le projet ne possède aucun numéro
- **THEN** CAB conserve cet état et permet un commit local explicitement autorisé sans tag.

#### Scenario: GIT avec NV
- **WHEN** un change porte GIT et NV et possède un numéro courant
- **THEN** CAB publie le commit du change et conserve le numéro et les tags locaux et distants.

#### Scenario: GITF avec NV sans premier numéro
- **WHEN** un projet configuré sans version porte GITF et NV
- **THEN** CAB publie la branche sans initialiser de numéro et conserve le reçu de livraison.

## REMOVED Requirements

### Requirement: Publication Git avec version conservée

**Reason**: Les règles et scénarios sont repris dans « Versionnage du RUN selon les mandats ».
**Migration**: Les mandats, effets, preuves et reçus existants restent couverts.
