## ADDED Requirements

### Requirement: Accueil et retrait d’une archive dans le même RUN

Pour chaque lot approuvé, FCM et FCMP MUST suivre un seul RUN d’accueil et de
retrait. Les identifiants du change et du RUN MUST dériver du périmètre et du
résultat attendu des tâches, sans préfixe imposé par le prompt ou le projet.

#### Scenario: Accueil qualifié puis retrait

- **WHEN** l’archive d’accueil a passé la qualification de l’étape 9 du RUN et que le retrait exact a été approuvé
- **THEN** CAB MUST autoriser le contrôle du retrait à l’étape 10 du même RUN
- **AND** CAB MUST publier le remplacement et le retrait à l’étape 11 avec les reçus correspondants.

#### Scenario: Reprise de publication

- **WHEN** le retrait est vérifié et que la publication est interrompue
- **THEN** CAB MUST conserver et relire le reçu du retrait dans le même RUN.
