## ADDED Requirements

### Requirement: Ajout des prompts de factorisation au catalogue installé
CAB MUST distribuer FCM en mode direct et FCMP en mode piloté et inscrire les deux codes dans l’index. Lors de la mise à jour des instances existantes, CAB MUST conserver les personnalisations ainsi que les états inactif et supprimé.

#### Scenario: Installation sur un catalogue déjà initialisé
- **WHEN** CAB charge un catalogue issu de la version distribuée précédente
- **THEN** les deux entrées sont résolubles et les documents distribués concernés sont mis à jour
- **AND** les documents divergents et les états locaux sont conservés
