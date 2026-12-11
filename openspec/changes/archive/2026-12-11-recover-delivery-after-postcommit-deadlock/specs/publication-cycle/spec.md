## ADDED Requirements

### Requirement: Reprise après interblocage sur un commit attesté

CAB MUST vérifier le commit, le tag, la version, les références distantes et l’absence d’étape aval émise avant d’autoriser la reprise d’une livraison concurrente interrompue par 40P01. La continuation MUST préserver le RUN, le reçu, le commit et les étapes achevées.

#### Scenario: Interruption avant le premier effet aval

- **GIVEN** une livraison UNKNOWN dont le commit et l’alignement de version sont attestés
- **WHEN** CAB vérifie le reçu d’interruption 40P01, l’absence de dispatch aval et la concordance des références
- **THEN** la reprise autorisée poursuit les étapes aval avec le commit d’origine sans recréer de livraison.

#### Scenario: Effet aval non écarté

- **WHEN** une étape aval a été ouverte ou une référence diverge
- **THEN** CAB refuse la continuation et conserve le reçu incertain.
