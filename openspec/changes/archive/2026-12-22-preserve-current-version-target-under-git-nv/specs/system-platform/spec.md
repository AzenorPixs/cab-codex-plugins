## MODIFIED Requirements

### Requirement: Versionnage du RUN selon les mandats

Sans publication ni livraison autorisée, CAB MUST consigner la conservation
de la version ou de son absence à l’étape Versionning des nouveaux RUN.
Une autorisation tardive MUST entraîner la réévaluation avant effet. NV MUST
conserver la version et les tags, et MAY accompagner un commit local explicitement
autorisé. CICD et CICDF MUST neutraliser NV. Le choix valide du développeur MUST
primer. GIT et GITF MUST respecter NV.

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

#### Scenario: Nouveau RUN avec travail local seulement

- **WHEN** aucun mandat ni aucune demande explicite ne prévoit une publication ou livraison
- **THEN** CAB consigne la version actuelle ou son absence à l’étape 5 sans calculer d’incrément

#### Scenario: Publication autorisée après le versionnage local

- **WHEN** une publication versionnée est autorisée après la conservation à l’étape 5
- **THEN** CAB requalifie le versionnage sur la version courante avant l’effet autorisé

#### Scenario: Reprendre un RUN existant

- **WHEN** un RUN antérieur reprend après la mise à jour
- **THEN** il conserve la politique appliquée à son cadrage et les reçus de la version déjà choisie

#### Scenario: Cible identique à la version conservée
- **WHEN** GIT ou GITF porte NV et la cible du contrat correspond à la version courante
- **THEN** CAB MUST traiter la cible comme une conservation sans sélectionner une nouvelle version ni créer de tag

#### Scenario: RUN Git NV qualifié avant la mise à jour de CAB
- **WHEN** un RUN de portée change sous GIT et NV conserve une cible antérieure attestée et que sa branche et la version publique avancent
- **THEN** CAB MUST reconnaître une conservation existante ou un reçu corrélé d’alignement sans écriture
- **AND** CAB MUST reprendre le même RUN sur la version courante et conserver le contrat, les reçus et les protections du worktree

#### Scenario: Préparation de version incertaine
- **WHEN** une tentative de préparation ultérieure est indécise ou que l’alignement historique a modifié des fichiers
- **THEN** CAB MUST refuser l’utilisation de cet alignement comme preuve de conservation
