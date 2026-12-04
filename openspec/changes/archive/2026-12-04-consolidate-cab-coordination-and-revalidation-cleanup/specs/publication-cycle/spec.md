## ADDED Requirements

### Requirement: Nettoyage avant clôture des revalidations

Une revalidation RCAM ou RCAMP MUST exécuter ses essais dans l’atelier CAB
sous /tmp et obtenir un reçu valide à l’étape 10 Nettoyage avant sa
clôture. L’audit MUST conserver l’archive, qualifier ses écarts sur preuves
et garder les reçus des essais échoués.

#### Scenario: Échec d’un essai connu

- **WHEN** une commande d’audit échoue avec un état terminal et que ses effets sont vérifiés
- **THEN** CAB MUST permettre le Nettoyage et conserver l’échec comme constat d’audit

#### Scenario: Effet incertain ou atelier encore utilisé

- **WHEN** un effet de test reste indéterminé ou qu’une restitution manque
- **THEN** CAB MUST empêcher de valider le Nettoyage et de clore la revalidation

#### Scenario: Archive avec résultat historique partiel

- **WHEN** l’audit vise une archive identifiable dont des tâches historiques restent ouvertes
- **THEN** CAB MUST permettre l’audit et le Nettoyage en conservant l’état des tâches
