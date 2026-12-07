## ADDED Requirements

### Requirement: Formalisation de l’intention du projet

IDP MUST s’exécuter en session directe pour un projet à l’état `intention`.
Il MUST établir le besoin, les personnes concernées, le résultat observable et
les questions ouvertes. Il MUST présenter le texte et obtenir sa validation
explicite avant de créer ou compléter `PROJECT.md`, en préservant le contenu utile.

#### Scenario: Fiche d’intention validée
- **GIVEN** un besoin identifié et un projet sans fiche d’intention
- **WHEN** le développeur valide le texte proposé
- **THEN** IDP écrit le seul contenu validé dans `PROJECT.md` et recommande EDP pour le début du cadrage.

#### Scenario: Informations insuffisantes
- **WHEN** le besoin reste à établir ou la validation manque
- **THEN** IDP MUST laisser le fichier intact et restituer les questions indispensables.

### Requirement: Prompts propres aux jalons spécificatifs

CAB MUST distribuer SIP/SIPP pour spécifier intégralement un projet au cadrage
mature sans travail spécificatif engagé, CSP/CSPP pour compléter un référentiel
sur écarts constatés et DIC/DICP pour déclarer tous les changes initiaux d’un
projet au référentiel mature. Chaque couple MUST partager son contrat métier.
Sa variante pilotée MUST appliquer le protocole CAB et transmettre ACSP.

#### Scenario: Spécification initiale
- **GIVEN** un cadrage mature et aucune spécification ni rédaction significative de change
- **WHEN** SIP ou SIPP est mandaté
- **THEN** il couvre le périmètre global avec le framework configuré et vérifie la traçabilité et la validité du référentiel.

#### Scenario: Référentiel partiel ou incomplet
- **WHEN** CSP ou CSPP est mandaté pour des écarts vérifiés aux états `specifying` ou ultérieurs
- **THEN** il réutilise les capacités pertinentes et complète seulement les spécifications nécessaires.

#### Scenario: Première déclaration exhaustive
- **GIVEN** un référentiel mature et aucun change initial déjà déclaré
- **WHEN** DIC ou DICP est mandaté
- **THEN** il prépare les changes couvrant tout le périmètre initial avec dépendances, tâches et critères, sans implémentation.

### Requirement: Orientation des diagnostics par état du projet

DOP et DOPP MUST lire `PROJECT_STATE` et corroborer le jalon avec les faits
du projet avant d’orienter. Ils MUST conserver les diagnostics et prérequis
existants, signaler les écarts et rester en lecture seule. DOPP MUST proposer
IDP et EDP en direct et la variante pilotée des autres prompts applicables.

#### Scenario: Premiers jalons et rattrapage
- **WHEN** l’état corroboré est `intention`, `framing`, `framing_complete`, `specifying` ou `specification_complete`
- **THEN** la première orientation métier applicable suit respectivement IDP, EDP, SIP/SIPP, CSP/CSPP ou DIC/DICP.
- **AND** les écarts résiduels de changes après déclaration initiale conduisent à GSCM/GSCMP côté couverture et les écarts canoniques exigent le mode référentiel explicite.

#### Scenario: Réalisation, livraison et exploitation
- **WHEN** le projet est en réalisation ou déjà livré et qu’il reste des changes ouverts
- **THEN** DOP et DOPP proposent CISM/CISMP pour un change admissible et signalent les bloqueurs.
- **AND** une demande explicite sur un projet en exploitation peut orienter vers SCM/SCMP.

#### Scenario: Preuves insuffisantes
- **WHEN** la clé est absente, invalide ou incompatible avec les faits
- **THEN** le diagnostic restitue l’écart et choisit les seules orientations étayées sans écrire la variable.
