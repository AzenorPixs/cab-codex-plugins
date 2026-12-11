## ADDED Requirements

### Requirement: Lecture de télémétrie après déplacement du journal Codex

Le collecteur de télémétrie MUST rechercher le SID exact dans l’index du compte lorsque le fichier lié manque. Il MUST vérifier le propriétaire, le SID, la racine applicable et la continuité de la source avant de lire le journal retrouvé. La vérification MUST laisser la liaison native et l’historique des reçus intacts.

#### Scenario: Journal déplacé vers les archives

- **WHEN** l’index désigne un nouveau chemin pour le SID et que le fichier vérifié conserve son identité
- **THEN** CAB relit les observations du journal archivé.

#### Scenario: Continuité non démontrée

- **WHEN** le journal est introuvable, diverge ou a changé d’identité sans preuve suffisante
- **THEN** la projection conserve une source indisponible et CAB expose le motif applicable.
