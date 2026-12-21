## ADDED Requirements

### Requirement: Accès direct aux fiches de modèles d’un projet

CAB MUST servir le point d’entrée de l’interface pour les URL de fiches de modèles d’un projet. L’accès aux données MUST suivre l’autorisation du projet.

#### Scenario: Ouvrir ou recharger une fiche projet

- **WHEN** le navigateur demande directement une URL de fiche dans Projets → Modèles
- **THEN** CAB sert l’interface et le routeur ouvre la fiche correspondante
- **AND** les droits du projet et de la fiche déterminent les opérations disponibles

### Requirement: Reconnaissance native d’un report TED publié

Lorsqu’un contrat exige le producteur natif ted-host, CAB MUST reconnaître le report attesté d’un RUN publié à partir de ses propres événements et de son commit publié.

#### Scenario: Clôturer un RUN dont le report TED est déjà acquis

- **WHEN** les événements du contrôle actif, de la revue et du report concordent avec la révision TED, qu’un test sur cette révision a réussi avant le report et que les octets reportés concordent avec le commit du reçu de publication
- **THEN** CAB enregistre une preuve immuable rattachée à ce même RUN et à cette publication
- **AND** la clôture réutilise la preuve sans réémettre le report ni la publication

#### Scenario: Refuser une preuve TED divergente

- **WHEN** un événement, une empreinte, une étape de test ou un fichier du commit ne concorde pas
- **THEN** CAB conserve le motif de preuve manquante et ne déduit aucune nouvelle réussite
