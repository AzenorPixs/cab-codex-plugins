## ADDED Requirements

### Requirement: Visibilité CAB des sessions directes

Les prompts de codage direct CISM et SCM MUST enregistrer dans SGS la session Codex native du change dès que ses identités sont connues, selon le contrat CAB distribué. Ils MUST conserver les identités et le binding pour la reprise. Une indisponibilité SGS ou une identité inconnue MUST être signalée sans fabrication de données et MUST NOT interrompre les tâches indépendantes. Ils MUST appliquer la fermeture directe CAB aux seules sessions éligibles.

#### Scenario: Session directe enregistrée
- **WHEN** les identités du projet, du change, du RUN et de la session native sont connues
- **THEN** le prompt enregistre cette session dans SGS pour sa visibilité au Web Monitor sans activer de pilotage

#### Scenario: SGS indisponible
- **WHEN** l'enregistrement SGS échoue
- **THEN** le prompt signale la lacune et poursuit les tâches indépendantes autorisées
