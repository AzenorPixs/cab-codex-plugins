## ADDED Requirements

### Requirement: Conserver ou requalifier une preuve après une livraison achevée

CAB MUST permettre à un contrôle local de déclarer que ses entrées sont comparées par contenu lisible et bits exécutables. Une preuve existante conserve le contrat sous lequel elle a été produite.

#### Scenario: Reporter des fichiers lus par un contrôle de contenu

- **WHEN** le contenu et le caractère exécutable des entrées restent identiques et le propriétaire du projet conserve leur accès en lecture
- **THEN** une variation des autres bits de permission ne périme pas une preuve établie sous ce contrat

#### Scenario: Requalifier après le nettoyage sans republier

- **WHEN** la clôture manque d’une preuve locale périmée après une livraison achevée avec les références et l’artefact vérifiés
- **THEN** CAB vérifie les entrées déclarées contre le commit livré et la source courante
- **AND** CAB autorise la commande de contrôle déclarée dans un atelier isolé, rattache son résultat à ce RUN et nettoie l’atelier avant clôture
- **AND** CAB préserve les preuves antérieures, refuse une source divergente ou un effet non réconcilié et conserve la livraison, le commit et le tag existants
