## ADDED Requirements

### Requirement: Complétion administrative d’une sonde de prévol TED exclusive clôturée

CAB SHALL permettre au propriétaire natif d’une sonde TED exclusive clôturée de compléter administrativement son cycle à partir du reçu de refus attendu et de son reçu terminal d’origine.

#### Scenario: Complément sur les preuves du même RUN

- **GIVEN** une sonde clôturée avec un refus natif TED attendu et un reçu terminal concordant
- **WHEN** son propriétaire applique une prévisualisation récente dans le même SID
- **THEN** CAB ajoute un reçu de complétion dans le même RUN et conserve ses reçus, son état terminal et son identité natifs
- **AND** CAB n’émet aucun prévol ou effet de codage, de déploiement ou de publication

#### Scenario: Preuves ou protections incompatibles

- **WHEN** une preuve diverge, une source métier est présente, un effet est protégé ou l’identité est incompatible
- **THEN** CAB refuse la complétion sans altérer la clôture d’origine

#### Scenario: Application concurrente ou réponse perdue

- **WHEN** la même demande est présentée en parallèle ou relue après une réponse perdue
- **THEN** CAB retourne le même reçu de complétion, refuse une intention divergente et empêche un second complément sur le même RUN
