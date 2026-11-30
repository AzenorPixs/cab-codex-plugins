## ADDED Requirements

### Requirement: Référentiel du cadrage codeur piloté

Le cadrage codeur MUST avoir pour source ACSP.md dans le référentiel des
prompts, résolu par l'entrée ACSP de l'index indiqué dans DEVOPS.md du projet
cible. Une copie locale consommateur MUST NOT être présentée comme source.
AGENTS.md MUST conserver les règles générales et la délégation de principe ;
le contrat CAB distribué MUST conserver les procédures techniques.

#### Scenario: Source locale divergente
- **WHEN** un consommateur possède une copie locale de règles pilotées
- **THEN** le cadrage codeur reste résolu depuis l'entrée ACSP du référentiel,
  sans créer de protocole local concurrent ni lancer une session par lecture

### Requirement: Validation initiale des écritures OpenSpec déléguées

Avant écriture, le codeur MUST présenter fichiers et modifications et attendre
la validation explicite de l'orchestrateur dans le cadrage initial. L'accord
MUST rester borné aux spécifications validées, à ses conditions et à l'absence
de révocation. Le codeur MUST NOT auto-valider ses modifications ni étendre
le périmètre. Commit et push MUST conserver leurs autorisations distinctes.

#### Scenario: Écriture couverte par le mandat autonome
- **WHEN** l'écriture proposée est couverte par le cadrage initial explicitement
  validé et ses conditions restent réunies
- **THEN** le codeur l'effectue sans validation intermédiaire supplémentaire,
  les exceptions et la revue finale de CAB restant applicables

#### Scenario: Délégation révoquée
- **WHEN** le développeur limite ou révoque la délégation
- **THEN** l'accord antérieur ne peut pas autoriser les écritures exclues

### Requirement: Récupération bornée sans rejeu incertain

Une référence inaccessible ou incohérente MUST être diagnostiquée sans
inventer d'autorisation ni relancer un effet incertain. Les récupérations
MUST rester déjà autorisées ; les travaux indépendants autorisés MAY continuer.
Une correction hors mandat MUST suivre la validation ou l'exception applicable,
sans extension implicite du périmètre.

#### Scenario: Effet dont le résultat est inconnu
- **WHEN** une opération pilotée ne possède pas de preuve de résultat
- **THEN** le codeur suit la réconciliation du contrat au lieu de rejouer l'effet
