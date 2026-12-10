## ADDED Requirements

### Requirement: Retour après réconciliation du bail de Publication

Après réconciliation sur preuves d’un bail de Publication, CAB MUST permettre
le retour au passage nécessaire du même RUN. Le journal de publication MUST
être requalifié à partir de la tête courante et les reçus antérieurs conservés.

#### Scenario: Retour après livraison sans effet

- **WHEN** le bail est expiré, le reçu de livraison établit l’absence d’effet et les preuves Git et du journal sont compatibles
- **THEN** CAB MUST permettre le retour au Nettoyage pour requalifier le passage Publication sans recommencer le RUN.
