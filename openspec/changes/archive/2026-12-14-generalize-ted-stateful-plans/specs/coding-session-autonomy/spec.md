## ADDED Requirements

### Requirement: Plans TED PostgreSQL successifs sur une même cible

Au prévol, CAB MUST vérifier l’état PostgreSQL et le runtime réellement utilisés par le consommateur et la capacité de restauration de la cible, indépendamment de la dernière migration accomplie. Avant tout effet, l’adaptateur MUST vérifier un plan administratif déclaratif lié au projet, au RUN, à la génération, aux empreintes exactes des fichiers, aux objets SQL concernés et à leur inverse.

#### Scenario: Nouveau plan après une migration terminée

- **GIVEN** la première opération a été confirmée et sa cible libérée
- **WHEN** une seconde opération présente un plan additif autorisé pour la même cible
- **THEN** CAB MUST observer l’état courant, préparer et appliquer le second plan au schéma actif, puis vérifier le témoin et la projection Electric concernés.

#### Scenario: Plan divergent ou restauration non admissible

- **WHEN** le plan, son identité ou ses empreintes divergent, ou son inverse perdrait des données
- **THEN** CAB MUST refuser l’effet concerné et restituer un motif exploitable sans révéler le contenu du plan.
- **AND** CAB MUST conserver la protection d’une opération dont l’effet ou la restauration reste à réconcilier.
