## ADDED Requirements

### Requirement: Réouverture administrative d’un blocage dû à une expiration

CAB MUST permettre à l’administrateur de reprendre un RUN dont le seul blocage prouvé résulte de l’expiration d’une réservation d’écriture. L’admission MUST vérifier le reçu, le change actif, l’identité du RUN, ses chemins et son index. CAB MUST conserver le reçu de blocage. Une publication, une reprise concurrente ou un effet incertain MUST interdire cette réouverture.

#### Scenario: Ancien blocage sans livraison

- **WHEN** l’administration confirme l’inspection exacte d’un blocage dû à l’expiration et les preuves concordent
- **THEN** CAB réouvre l’étape interrompue sur le même RUN et conserve le reçu initial dans l’audit

#### Scenario: Clôture pendant une expiration récupérable

- **WHEN** la seule raison de la clôture BLOQUÉ serait une réservation expirée de la tentative active
- **THEN** CAB demande d’abord la réconciliation du passage
