## ADDED Requirements

### Requirement: Réouverture administrative d’un RUN bloqué à Vérifications avant publication

CAB MUST permettre à l’administrateur local de rétablir un RUN direct à son passage de Vérifications après une clôture bloquée attestée avant publication. CAB MUST lier cette action à la validation du développeur et à l’empreinte d’un aperçu des preuves.

#### Scenario: Rétablir le même RUN avec ses reçus

- **WHEN** la clôture bloquée, le change actif et les contrôles terminaux dont un échec sont tous attestés
- **AND** les preuves et la révision de l’aperçu concordent et aucun effet ou RUN concurrent ne protège la reprise
- **THEN** CAB rétablit le même RUN à Vérifications avec son SID, ses mandats et ses reçus
- **AND** CAB ne lance aucune tentative ni vérification et conserve le reçu initial de clôture dans l’audit
- **AND** la même demande retrouve son reçu

#### Scenario: Refuser une reprise protégée

- **WHEN** la demande présente une empreinte périmée, une publication, un effet incertain ou une identité divergente
- **THEN** CAB refuse la transition et conserve l’état observé
