## MODIFIED Requirements

### Requirement: Décompte d’étapes réalisées par RUN

CAB MUST compter les étapes distinctes du profil enregistré avec début et fin attestés. CAB MUST créditer chaque identifiant au plus une fois. Les tentatives ouvertes, annulées, échouées ou d’issue incertaine MUST rester exclues. CAB MUST conserver en PostgreSQL le nombre validé et le dénominateur du profil par RUN.

#### Scenario: Une même étape est terminée plusieurs fois

- **WHEN** CAB enregistre quatre tentatives terminées de la même étape
- **THEN** cette étape contribue une seule fois au nombre validé, y compris après restauration de la projection.

#### Scenario: Clôture historique partielle

- **WHEN** dix étapes distinctes sont terminées et qu’une clôture historique est attestée par sa seule borne de fin
- **THEN** le compteur est 10/12 et la dernière étape indiquée est Clôture.

## ADDED Requirements

### Requirement: Validation des étapes dispensées

CAB MUST créditer un passage dispensé uniquement lorsque la décision native de non-applicabilité et la validation attestent la même tentative. CAB MUST préserver l’état sans exécution du passage et l’exclure des mesures d’exécution.

#### Scenario: Publication non demandée

- **GIVEN** un RUN sans mandat de livraison dont les onze autres étapes sont validées
- **WHEN** CAB constate que la publication est non requise et que le passage est validé
- **THEN** le compteur est 12/12 et le détail indique que la publication non demandée est validée
- **AND** CAB ne déclenche aucun effet de publication et exclut le passage des mesures d’exécution.

#### Scenario: Décision sans validation correspondante

- **WHEN** seule la dispense ou une validation d’une autre tentative est attestée
- **THEN** le passage ne contribue pas au compteur.
