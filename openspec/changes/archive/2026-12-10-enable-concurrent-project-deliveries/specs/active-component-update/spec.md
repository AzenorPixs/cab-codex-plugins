## ADDED Requirements

### Requirement: Activation ordonnée des livraisons attestées

CABU MUST lier la préparation d’un paquet à l’empreinte attestée par le reçu CICDF. L’installation, la migration et la bascule MUST rester exclusives sur l’hôte. Après acquisition du créneau, CABU MUST contrôler la version effectivement installée.

#### Scenario: Une activation automatique est devenue obsolète
- **WHEN** une version plus récente est déjà installée et vérifiée
- **THEN** CABU conserve la provenance du reçu devenu obsolète et laisse la version servie en place.
