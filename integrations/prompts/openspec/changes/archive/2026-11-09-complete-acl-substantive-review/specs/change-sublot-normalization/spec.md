## ADDED Requirements

### Requirement: Revue de fond et plan de convergence

ACL MUST examiner chaque unité du périmètre, ses tâches, dépendances, critères et preuves accessibles avec leurs sources, dates et portées. Si la revue ou ces vérifications restent incomplètes, ACL MUST présenter un plan de convergence par fichier et unité, avec corrections identifiées, justifications, dépendances, validations et contrôles. Il MUST signaler les investigations et limites empêchant une liste complète. Ce plan MUST NOT autoriser d’écriture ni modifier les validations propres à ACL.

#### Scenario: Revue incomplète avec écarts identifiés

- **WHEN** une unité possède une dépendance ou une preuve non vérifiée
- **THEN** ACL présente les vérifications et corrections identifiées par fichier, les conditions de reprise et les contrôles de clôture, sans déclarer la revue globale achevée.

#### Scenario: Source inaccessible

- **WHEN** une source nécessaire à la revue est inaccessible
- **THEN** ACL identifie les unités et fichiers affectés, les investigations nécessaires et la limite de couverture, sans inventer de correction ni prétendre la liste exhaustive.

#### Scenario: Achèvement de la revue

- **WHEN** chaque unité du périmètre, ses dépendances et ses preuves ont été examinées et que les écarts identifiés sont résolus et vérifiés
- **THEN** ACL peut conclure à la revue globale achevée en citant ses preuves et sa couverture, sous réserve des autres conditions de clôture applicables.
