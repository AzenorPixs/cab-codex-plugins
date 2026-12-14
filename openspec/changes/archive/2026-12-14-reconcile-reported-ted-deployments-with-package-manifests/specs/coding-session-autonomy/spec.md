## ADDED Requirements

### Requirement: Attribution des écarts du paquet actif à un report TED

CAB MUST distinguer le paquet conforme au manifeste, la génération active attribuable à un report TED vérifié et la dérive non attribuable. Cette attribution MUST utiliser la version, le manifeste de référence, un reçu de report du même projet et les empreintes des charges utiles observées. Lorsqu'un adaptateur avec état est concerné, CAB MUST vérifier aussi la génération du consommateur et les composantes attestées. L'attribution seule MUST NOT autoriser une nouvelle écriture sur le paquet.

#### Scenario: Génération active déjà reportée

- **WHEN** les charges utiles actives divergent du manifeste et correspondent intégralement à un report TED attesté du même déploiement
- **THEN** CAB identifie la génération reportée en attente de paquet et suspend le nouveau prévol avant écriture

#### Scenario: Dérive non attribuable

- **WHEN** le reçu manque ou la version, le manifeste, les charges utiles ou une preuve de l'adaptateur divergent
- **THEN** CAB conserve le refus d'intégrité et préserve le déploiement actif

#### Scenario: Paquet réconcilié

- **WHEN** CABU vérifie l'installation d'un paquet portant les sources reportées et l'alignement avec son manifeste
- **THEN** CAB réévalue le prévol du RUN initial selon ses contrôles ordinaires
