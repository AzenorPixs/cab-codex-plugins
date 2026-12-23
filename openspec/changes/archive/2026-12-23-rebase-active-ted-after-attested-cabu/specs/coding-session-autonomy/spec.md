## ADDED Requirements

### Requirement: Reprendre une génération TED active après avance de version avant report

CAB MUST permettre au même RUN de requalifier le Web et le runtime CAB actifs avant report après une mise à jour CABU attestée, si le schéma est inchangé. CAB MUST vérifier l’ancienne opération, la nouvelle base et les préimages des sources.

#### Scenario: Préserver les générations et les points de restauration

- **WHEN** la bascule antérieure et son point de restauration sont attestés et la nouvelle base CABU est conforme
- **THEN** CAB conserve les reçus et le point antérieurs et reconstruit un candidat avec les mêmes octets édités
- **AND** CAB utilise un point distinct pour la nouvelle bascule avant report et publication

#### Scenario: Réponse perdue ou effet protégé

- **WHEN** la même demande revient après une réponse perdue
- **THEN** CAB retrouve l’intention et le même reçu sans réémettre l’ancien effet
- **AND** CAB refuse toute reprise sur une ancienne opération incertaine, une migration ou une empreinte divergente
