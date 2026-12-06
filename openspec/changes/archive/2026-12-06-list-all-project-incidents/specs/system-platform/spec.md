## ADDED Requirements

### Requirement: Registre global des incidents des projets
Le menu Projets MUST proposer la page globale Incidents. Le registre MUST limiter la recherche, la pagination et le flux d’actualisation aux incidents rattachés aux projets autorisés. La première colonne « Projets » MUST ouvrir le registre du projet de la ligne.

#### Scenario: Suivi de plusieurs projets
- **WHEN** la page globale est ouverte
- **THEN** les incidents sont répartis entre « En cours », sélectionné par défaut, et « Résolus » selon leur état
- **AND** la recherche peut porter sur le nom ou l’identifiant du projet

#### Scenario: Portée du registre et de son flux
- **WHEN** un acteur autorisé à consulter une partie des projets utilise le registre ou le flux global
- **THEN** il reçoit uniquement les incidents de ces projets, même s’il fournit ses propres paramètres de portée

#### Scenario: Résolution dans une autre session
- **WHEN** un incident visible change d’état
- **THEN** le registre relit l’onglet sélectionné et l’incident devient consultable dans le groupe correspondant

#### Scenario: Présentation commune des registres
- **WHEN** l’utilisateur consulte une page Incidents globale ou par projet
- **THEN** les onglets utilisent la typographie des onglets des Sessions et le libellé « Registre des Incidents » se trouve sous les onglets
