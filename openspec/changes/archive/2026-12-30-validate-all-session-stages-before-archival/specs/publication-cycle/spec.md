## MODIFIED Requirements

### Requirement: Clôture d’un RUN de développement sur preuve d’une reprise livrée

CAB MUST permettre à l’administrateur local de préparer la clôture d’un RUN de développement bloqué dont la reprise du même change est liée, livrée et clôturée dans la même session. CAB MUST conserver le contrat de développement et le reçu de blocage.

#### Scenario: Clore sur une preuve de reprise admissible

- **WHEN** la reprise couvre les chemins et les critères initiaux, le change est archivé et aucun effet ni réservation ne protège le RUN initial
- **THEN** CAB permet d’ouvrir et de valider chaque passage manquant dans l’ordre
- **AND** CAB enregistre un reçu CLOSED après la dernière validation, en citant la clôture de la reprise, sa livraison et le reçu de blocage initial
- **AND** CAB ne rejoue aucune opération, livraison ni activation

#### Scenario: Refuser une preuve divergente

- **WHEN** le périmètre, l’identité, la qualification, le reçu ou l’état des effets diverge de l’aperçu
- **THEN** CAB refuse la transition et conserve le dernier état attesté

#### Scenario: Reprendre une demande après réponse perdue

- **WHEN** la même demande autorisée est présentée de nouveau avec le même identifiant
- **THEN** CAB restitue le même reçu et refuse toute autre intention sous cet identifiant

#### Scenario: Régulariser une clôture déjà enregistrée

- **WHEN** une clôture sur reprise livrée a été enregistrée alors que des passages du RUN initial restent à valider
- **THEN** CAB conserve les reçus de blocage et de clôture existants, et enregistre une validation distincte pour chaque passage restant

### Requirement: Dispenses propres au profil du RUN

CAB MUST ouvrir et valider chaque passage que le profil enregistré dispense explicitement. Les deux reçus MUST désigner la même tentative et citer le motif. CAB MUST préserver l’absence d’exécution et MUST exiger les attestations normales pour les autres étapes.

#### Scenario: Revalidation d’une archive

- **GIVEN** le profil de revalidation RCAM ou RCAMP à cinq étapes requises
- **WHEN** le RUN avance entre deux étapes requises
- **THEN** CAB ouvre et valide chaque dispense intermédiaire avant d’ouvrir l’étape requise suivante

#### Scenario: Parcours requis incomplet

- **WHEN** une étape requise reste en attente, en échec ou d’issue incertaine
- **THEN** les dispenses ne créditent pas cette étape et l’archivage final reste protégé

## ADDED Requirements

### Requirement: Validation intégrale avant archivage final d’une session CAB

L’archivage final d’une session CAB régie par un cycle de douze étapes MUST exiger une ouverture et une validation attestées pour chacune des douze étapes.

#### Scenario: Valider un passage sans action

- **WHEN** le profil ou la reprise dispense une étape d’effet
- **THEN** CAB enregistre son ouverture et sa validation sur la même tentative et indique le motif de dispense

#### Scenario: Protéger l’archivage final

- **WHEN** au moins une étape ne dispose pas d’une validation sur sa tentative courante
- **THEN** CAB refuse le nouvel archivage final de la session et indique les étapes manquantes
- **AND** l’archivage OpenSpec reste exécuté à l’étape 9 selon ses propres critères
