## MODIFIED Requirements

### Requirement: Décompte d’étapes réalisées par RUN

CAB MUST compter les étapes distinctes du profil enregistré avec début et fin attestés. CAB MUST créditer chaque identifiant au plus une fois. Les tentatives ouvertes, annulées, échouées ou d’issue incertaine MUST rester exclues. CAB MUST conserver en PostgreSQL le nombre validé et le dénominateur du profil par RUN.

#### Scenario: Une même étape est terminée plusieurs fois

- **WHEN** CAB enregistre quatre tentatives terminées de la même étape
- **THEN** cette étape contribue une seule fois au nombre validé, y compris après restauration de la projection.

#### Scenario: Clôture historique partielle

- **WHEN** dix étapes distinctes sont terminées et qu’une clôture historique est attestée par sa seule borne de fin
- **THEN** le compteur est 10/12 et la dernière étape indiquée est Clôture.

#### Scenario: Validation et collecte statistique concurrentes

- **WHEN** la validation d’une étape et la collecte statistique de la même session native s’exécutent en parallèle
- **THEN** CAB MUST projeter la progression sur le RUN sans prendre un verrou d’écriture sur la session native
- **AND** CAB MUST conserver le décompte de chaque RUN et appliquer les conditions ordinaires de clôture.
