## MODIFIED Requirements

### Requirement: Worktree Git isolé par change

Pour un nouveau change sous GIT ou CICD sans mandat GITF ni CICDF, CAB MUST préparer un worktree enregistré et une branche privée avant les écritures. Il MUST lier le worktree au projet, au change, à son propriétaire, au commit de base et à la branche cible. Les preuves MUST identifier l’arborescence effectivement utilisée.

#### Scenario: Deux changes modifient le même chemin
- **WHEN** deux RUNs admissibles travaillent dans des worktrees distincts du dépôt commun
- **THEN** chaque écriture et chaque indexation portent sur la copie du change concerné
- **AND** les ressources réellement partagées restent soumises à leurs réservations

#### Scenario: Reprise du même change
- **WHEN** CAB vérifie le dépôt commun, le worktree, la base, les preuves et l’absence de propriétaire concurrent
- **THEN** il rattache le RUN autorisé au worktree existant sans remplacer les identifiants historiques

#### Scenario: Ajout tardif d’un mandat de publication
- **WHEN** un RUN a déjà écrit dans l’arborescence commune avant l’ajout de GIT ou de CICD
- **THEN** CAB présente les chemins, états, empreintes et preuves à transférer avant tout transfert approuvé


Pour les mandats GITF ou CICDF, CAB MUST exposer `worktree_required=false` et MUST dispenser le RUN de la préparation obligatoire d’un worktree. Cette règle MUST primer sur les mandats GIT et CICD et sur une exigence antérieure mémorisée. CAB MUST conserver le worktree déjà préparé et sa provenance jusqu’à sa restitution vérifiée. Le candidat de livraison intégrale et ses artefacts MUST rester isolés selon leur contrat de publication.

#### Scenario: Mandat intégral seul, mixte ou ajouté
- **WHEN** les mandats effectifs d’un RUN nouveau ou ouvert comprennent GITF ou CICDF
- **THEN** le prévol MUST accepter l’absence de worktree et le contexte Git MUST exposer `worktree_required=false`

#### Scenario: Mandat intégral ajouté à un RUN ayant un worktree
- **WHEN** un RUN avec un worktree déjà préparé reçoit GITF ou CICDF
- **THEN** CAB MUST appliquer la dispense et conserver la racine de travail et les preuves existantes

#### Scenario: Candidats CICDF depuis la racine partagée
- **WHEN** deux livraisons CICDF qualifiées du même projet partent de la racine partagée
- **THEN** CAB MUST isoler les candidats et leurs artefacts et coordonner les écritures partagées par leurs réservations existantes
