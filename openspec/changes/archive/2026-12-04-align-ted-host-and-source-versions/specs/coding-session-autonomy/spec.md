## ADDED Requirements

### Requirement: Version initiale et preuves du déploiement TED

CAB MUST comparer la version effective du déploiement à la version des sources avant d’admettre TED. Après l’admission, les étapes de travail, restauration, essai, revue et report MUST contrôler les chemins et les empreintes des fichiers réservés indépendamment de la version de l’artefact installé.

#### Scenario: Artefact antérieur pendant le travail

- **WHEN** TED a qualifié le déploiement et les fichiers réservés correspondent à l’état attendu
- **THEN** la version de l’artefact installé ne bloque ni l’essai sur l’hôte ni le report des fichiers revus

#### Scenario: Version initiale divergente

- **WHEN** la version effective du déploiement diffère de celle des sources au prévol
- **THEN** CAB MUST refuser l’admission TED avant tout effet
