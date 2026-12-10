## ADDED Requirements

### Requirement: Décompte d’étapes réalisées par RUN
CAB MUST compter les étapes distinctes du profil enregistré qui disposent d’au moins un passage terminé avec début et fin attestés. CAB MUST créditer chaque identifiant au plus une fois par RUN. Une tentative ouverte, annulée, échouée ou enregistrée comme non requise MUST être exclue de ce compteur. CAB MUST conserver en PostgreSQL le nombre réalisé et le dénominateur du profil par RUN dans sa session de codage.

#### Scenario: Une même étape est terminée plusieurs fois
- **WHEN** CAB enregistre quatre tentatives terminées de la même étape
- **THEN** cette étape contribue une seule fois au nombre réalisé, y compris après restauration de la projection.

#### Scenario: Clôture historique partielle
- **WHEN** dix étapes distinctes sont terminées et qu’une clôture historique est attestée par sa seule borne de fin
- **THEN** le compteur est 10/12 et la dernière étape indiquée est Clôture.
