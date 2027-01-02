## ADDED Requirements

### Requirement: Consentement à une génération TED Web partagée

CAB MUST permettre à plusieurs RUNs TED autorisés de faire qualifier leurs contributions Web sur une même génération active. Le choix du parcours MUST être explicite et lié au RUN, à la cible et à la révision privée qualifiée. Une modification du runtime ou du schéma MUST refuser l’admission à ce parcours avant effet.

#### Scenario: Associer deux candidats qualifiés

- **GIVEN** deux RUNs ont choisi le mode partagé et disposent chacun d’une révision Web privée qualifiée
- **WHEN** CAB admet leurs contributions compatibles sur une génération commune
- **THEN** CAB MUST préserver l’identité, les chemins autorisés et les preuves privées de chaque RUN
- **AND** CAB MUST permettre à chacun de qualifier son périmètre sur la même génération du portail actif

### Requirement: Corriger une racine d’atelier dans le RUN admis

CAB MUST vérifier les racines d’outils déclarées avant la création du RUN. Après un refus d’atelier antérieur au dispatch, CAB MUST permettre de remplacer une racine déclarée par sa cible canonique sur le même RUN et sa même génération. Le moteur MUST conserver les écritures et les reçus précédents, exiger un cadrage concordant et protéger les effets déjà émis ou incertains.

#### Scenario: Reprendre après un refus de racine non canonique

- **GIVEN** un RUN existe avec une racine non canonique et les contrôles concernés ont été refusés avant dispatch
- **WHEN** la connexion native autorisée fournit la cible canonique et le digest de cadrage courant
- **THEN** CAB MUST enregistrer la correction dans le même RUN et permettre de qualifier la nouvelle tentative
- **AND** la répétition de la même demande MUST retourner le même reçu, tandis qu’un effet émis ou incertain MUST suspendre la correction

## MODIFIED Requirements

### Requirement: Reprendre un index PENDING dans la même session pour livrer

CAB MUST permettre à un RUN direct de livraison de préparer son worktree à partir de l’index PENDING du même change et de la même session après la clôture bloquée du RUN de développement. CAB MUST conserver l’identité de l’index et la provenance des écritures.

#### Scenario: Reprendre les écritures qualifiées

- **WHEN** la base Git concorde et que l’index ne contient aucune entrée indexée, réservation active ou effet Git
- **AND** les fichiers du projet correspondent aux empreintes des écritures attestées
- **THEN** CAB prépare le worktree et relève les empreintes des copies correspondantes en conservant les preuves originales

#### Scenario: Protéger les écritures et les effets

- **WHEN** la session, le RUN source, la base Git, le périmètre ou une empreinte diverge, ou qu’un effet Git existe
- **THEN** CAB refuse la reprise sans remplacer l’index ni les sources

#### Scenario: Transférer un worktree existant avec son index

- **GIVEN** le RUN clôturé en état bloqué possède déjà le worktree de l’index PENDING
- **WHEN** le RUN de reprise déjà admis demande la préparation et que le reçu de clôture, la base Git, le worktree et les empreintes des écritures concordent
- **THEN** CAB MUST transférer l’index et le worktree dans une seule transaction, sans nouvelle copie, nouveau RUN ou réécriture des sources
- **AND** CAB MUST conserver l’identité et les preuves du prédécesseur et retourner le même rattachement après une réponse perdue
