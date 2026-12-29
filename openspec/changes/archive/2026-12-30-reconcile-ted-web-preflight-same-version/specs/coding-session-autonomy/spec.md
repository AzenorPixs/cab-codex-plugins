## ADDED Requirements

### Requirement: Renouveler un prévol Web TED inutilisé à version identique

CAB MUST permettre à l’autorité du RUN de renouveler un prévol Web TED inutilisé sur une génération différente à version et marqueur identiques. CAB MUST utiliser le reçu courant, les réservations de la cible, les mêmes chemins et le même adaptateur.

#### Scenario: Renouveler le prévol d’une génération vérifiée

- **WHEN** la génération active a changé, le build de référence reproduit les ressources observées sur le consommateur actif et les préimages cadrées concordent
- **AND** les empreintes du runtime et du schéma contrôlés restent identiques le cas échéant
- **THEN** CAB enregistre un nouveau candidat et un nouveau prévol pour le même RUN
- **AND** CAB conserve le reçu précédent et ne modifie pas le déploiement pendant le renouvellement

#### Scenario: Protéger le prévol contre une divergence ou des effets existants

- **WHEN** la génération ou sa provenance diverge, le reçu est périmé, une édition ou une opération a commencé, ou un effet est indéterminé
- **THEN** CAB refuse le renouvellement et conserve le prévol existant

### Requirement: Reprendre un index PENDING dans la même session pour livrer

CAB MUST permettre à un RUN direct de livraison de préparer son worktree à partir de l’index PENDING du même change et de la même session après la clôture bloquée du RUN de développement. CAB MUST conserver l’identité de l’index et la provenance des écritures.

#### Scenario: Reprendre les écritures qualifiées

- **WHEN** la base Git concorde et que l’index ne contient aucune entrée indexée, réservation active ou effet Git
- **AND** les fichiers du projet correspondent aux empreintes des écritures attestées
- **THEN** CAB prépare le worktree et relève les empreintes des copies correspondantes en conservant les preuves originales

#### Scenario: Protéger les écritures et les effets

- **WHEN** la session, le RUN source, la base Git, le périmètre ou une empreinte diverge, ou qu’un effet Git existe
- **THEN** CAB refuse la reprise sans remplacer l’index ni les sources
