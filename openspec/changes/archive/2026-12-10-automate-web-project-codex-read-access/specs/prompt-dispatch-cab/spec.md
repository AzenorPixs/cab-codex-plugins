## ADDED Requirements

### Requirement: Attribution de consultation aux profils associés au créateur Web

CAB MUST réutiliser le droit révocable de consultation du projet pour les profils Codex admissibles associés à son créateur Web vérifié. CAB MUST réconcilier ces droits au passage à `READY`, à la mise à jour et après l’activation d’une association. La réconciliation MUST être idempotente et préserver les révocations explicites.

#### Scenario: Créer un projet Web avec un profil associé
- **WHEN** un projet créé depuis le Web par un compte ayant une association vérifiée passe à `READY`
- **THEN** le profil associé obtient le droit de consultation existant, soumis aux contrôles de contexte et de racine à chaque appel

#### Scenario: Rattraper un projet historique vérifiable
- **WHEN** CAB réconcilie un projet historique `READY` dont le créateur et les destinataires sont vérifiés et sans révocation applicable
- **THEN** CAB attribue le droit de consultation une seule fois
- **AND** le périmètre de travail, la modification du projet et le droit d’ouvrir un RUN restent indépendants de ce droit

#### Scenario: Révoquer un droit attribué automatiquement
- **WHEN** un administrateur révoque explicitement le droit de consultation d’un profil sur un projet
- **THEN** les relances et nouvelles associations ne le réattribuent pas automatiquement
