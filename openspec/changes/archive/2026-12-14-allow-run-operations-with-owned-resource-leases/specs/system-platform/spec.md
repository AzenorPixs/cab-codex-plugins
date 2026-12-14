## MODIFIED Requirements

### Requirement: Contrat initial de finalisation autonome
CAB MUST conserver le cadrage métier immutable par RUN : nature, critères,
preuves attendues et décisions réservées. Les clients MUST pouvoir le déclarer
au cadrage. Une adoption explicite unique MAY être admise avant effet/revue/gel ;
les RUN anciens ou importés MUST NOT être migrés implicitement. Le seul argv
d'un contrôle récupérable MAY être révisé par son codeur propriétaire, directement
ou en piloté, sans validation intermédiaire, avec justification et empreinte attendue.

#### Scenario: Cadrage direct ou piloté
- **WHEN** un contrat couvre les critères avec checks ou preuves attendues
- **THEN** CAB le conserve et pilote sa finalisation sans soumission finale du codeur

#### Scenario: Validation pure du cadrage
- **WHEN** un agent consulte cab_contract ou finalization_validate avant admission
- **THEN** il reçoit les champs stricts, les natures et types de preuves, puis le contrat validé ou le code de refus, sans création de RUN ni effet

#### Scenario: Correction du contrat au prévol
- **WHEN** l'autorité corrige le contrat avant toute opération, preuve, modification de source, revue, gel ou import
- **THEN** finalization.configure accepte un contrat couvrant les mêmes critères, conserve l'ancien contrat et ses empreintes dans l'événement, et ne déclenche aucun travail

#### Scenario: Correction autonome d'un contrôle
- **WHEN** le propriétaire corrige un contrôle non exécuté, échoué ou périmé sans effet indécis, gel, import, revue ou clôture
- **THEN** CAB conserve ancien contrat et reçus, incrémente la révision du contrôle et exige une preuve nouvelle sans modifier les exigences métier

#### Scenario: Correction sous le bail du RUN
- **GIVEN** la tentative détient une réservation de ressource active et le premier contrôle est terminé en échec
- **WHEN** le propriétaire corrige la commande et relance le contrôle dans la même tentative
- **THEN** CAB conserve le même bail pendant la révision et la relance, conserve le reçu initial et attend une preuve de la nouvelle révision

#### Scenario: Protection d’un effet indécis
- **WHEN** le RUN détient le bail et garde un effet non terminal ou indécis
- **THEN** CAB refuse la révision et préserve le bail et l’historique

#### Scenario: Requête concurrente ou retour à un ancien contrôle
- **WHEN** une révision vise une empreinte périmée ou réutilise un ancien argv
- **THEN** CAB refuse la concurrence périmée et ne réactive jamais un succès d'une révision antérieure ; un doublon identique conserve son reçu
