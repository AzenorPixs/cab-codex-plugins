## MODIFIED Requirements

### Requirement: Validation des étapes dispensées

CAB MUST créditer un passage dispensé uniquement lorsque la décision native finale de non-applicabilité et la validation attestent la même tentative. CAB MUST préserver l’état sans exécution du passage et l’exclure des mesures d’exécution.

#### Scenario: Publication non demandée

- **GIVEN** un RUN sans mandat de livraison dont les onze autres étapes sont validées
- **WHEN** CAB constate que la publication est non requise et que le passage est validé
- **THEN** le compteur est 12/12 et le détail indique que la publication non demandée est validée
- **AND** CAB ne déclenche aucun effet de publication et exclut le passage des mesures d’exécution.

#### Scenario: Publication dispensée après le Changelog

- **GIVEN** une tentative de Publication ouverte en attente du Changelog local
- **WHEN** CAB consigne la dispense finale de publication et valide la même tentative
- **THEN** le passage compte une fois, y compris au recalcul historique.

#### Scenario: Décision sans validation correspondante

- **WHEN** seule la dispense ou une validation d’une autre tentative est attestée
- **THEN** le passage ne contribue pas au compteur.

## ADDED Requirements

### Requirement: Dispenses propres au profil du RUN

CAB MUST créditer les étapes que le profil enregistré dispense explicitement dès que le RUN dispose d’un début de passage observé. CAB MUST exiger les attestations normales pour les étapes requises et MUST NOT attribuer de mesures d’exécution aux étapes dispensées par le profil.

#### Scenario: Revalidation d’une archive

- **GIVEN** le profil de revalidation RCAM ou RCAMP à cinq étapes requises
- **WHEN** les cinq étapes sont validées et la clôture attestée
- **THEN** les sept dispenses du profil portent le compteur à 12/12.

#### Scenario: Parcours requis incomplet

- **WHEN** une étape requise reste en attente, en échec ou d’issue incertaine
- **THEN** la dispense propre au profil ne crédite pas cette étape.
