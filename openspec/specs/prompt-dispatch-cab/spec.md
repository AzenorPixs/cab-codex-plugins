# prompt-dispatch-cab Specification

## Purpose

Résoudre les prompts du projet courant depuis le catalogue versionné de CAB et distribuer le point d’entrée PROMPT avec le protocole CAB.

## Requirements

### Requirement: Résolution authentifiée du catalogue CAB
CAB MUST résoudre le projet courant parmi les projets autorisés et consulter les prompts du catalogue Actions. La résolution MUST NOT lire DEVOPS.md pour localiser un prompt, écrire dans le catalogue ni ouvrir un RUN. LIST MUST retourner les métadonnées sans Markdown. Un code MUST retourner la révision active, son mode, sa version, son empreinte et son Markdown, ou une erreur explicite.

#### Scenario: Consulter depuis un projet autorisé sans rubrique Prompts
- **WHEN** la racine d’un projet autorisé est transmise avec LIST ou un code actif
- **THEN** le catalogue CAB répond indépendamment du contenu de DEVOPS.md du projet
- **AND** LIST n’affiche pas les corps Markdown et aucune consultation ne crée un RUN

#### Scenario: Action non disponible
- **WHEN** le projet est hors périmètre ou le code désigne un prompt absent, inactif ou supprimé
- **THEN** CAB refuse la résolution sans chercher une autre source

### Requirement: Codes et variantes de PROMPT
Le résolveur MUST admettre les codes actifs, les aliases GCM et GCMP vers GSCM et GSCMP, ainsi que CISMx, 1CISMx, CISMPx et 1CISMPx, avec un entier décimal ASCII positif sans zéro initial. Le préfixe 1 MUST conserver le RUN et borner le cycle à un change et sa clôture. RDB MUST se résoudre en mode direct.

#### Scenario: RDB direct et variantes historiques
- **WHEN** le développeur invoque RDB depuis un projet autorisé
- **THEN** le résolveur charge le Markdown versionné de RDB en mode direct, sans RUN
- **AND** 1CISMP3 conserve le RUN CISMP3 et une limite d’un change

### Requirement: Distribution et références en exécution
Le paquet CAB MUST exposer la commande source PROMPT, le skill invocable par `$prompt` et son manifeste de marketplace. L’agent MUST résoudre également les références imbriquées via CAB et appliquer le profil CAB distribué correspondant à la procédure. Il MUST distinguer la consultation de l’exécution et respecter les préconditions de la procédure.

#### Scenario: Renvoi historique entre procédures
- **WHEN** un prompt résolu renvoie à un autre prompt par un ancien chemin déclaré dans DEVOPS.md
- **THEN** l’agent résout ce renvoi auprès du même catalogue CAB et poursuit selon le protocole distribué

### Requirement: Corpus livré sans TED

Le corpus distribué par CAB MUST exclure le prompt TED et son entrée d’index.

#### Scenario: Examiner le corpus de la livraison CAB

- **WHEN** le paquet CAB est construit
- **THEN** le corpus distribué ne contient ni le document TED ni son entrée d’index

### Requirement: Corpus de prompts CAB indépendant de DEVOPS.md

Les prompts distribués, leur index et leurs références de coordination MUST
être dépourvus de renvoi à DEVOPS.md. Les références entre procédures MUST
désigner le catalogue CAB. Le cadrage d'environnement et les autorisations
MUST suivre les règles applicables au projet réel.

#### Scenario: Charger un cadrage de codage depuis le catalogue
- **WHEN** une procédure CAB actuelle renvoie à un autre prompt ou au cadrage codeur
- **THEN** l'agent résout la référence depuis CAB sans consulter un fichier projet pour localiser la procédure.

### Requirement: Inventaire de nettoyage contrôlé du projet

NCP et NCPP MUST examiner les chemins dans la racine autorisée en
lecture seule. Ils MUST fonder leurs propositions sur les cadrages,
OpenSpec, le code et ses consommateurs. Chaque suppression MUST attendre
une validation explicite du développeur portant sur des chemins précis
et leur justification. Une limite de lecture ou un usage incertain MUST
être signalé.

#### Scenario: Inventaire direct ou piloté

- **WHEN** le développeur invoque NCP ou NCPP
- **THEN** PROMPT MUST résoudre respectivement le mode direct ou piloté. Le processus inventorie sans modifier le projet

#### Scenario: Sources obsolètes et fichiers étrangers

- **WHEN** un fichier est démontré obsolète ou un artefact sans usage pour le projet est établi
- **THEN** le prompt MUST présenter son chemin, la raison, les preuves et les contrôles du lot. Pour un dossier, la proposition MUST couvrir ses descendants

#### Scenario: Approbation limitée

- **WHEN** le développeur valide un lot précis
- **THEN** le prompt MUST revérifier sa portée et son état courant avant toute suppression autorisée

### Requirement: Orientation rapide vers le nettoyage contrôlé

DOP et DOPP MUST rechercher rapidement des indices de chemins étrangers
ou obsolètes dans la racine du projet. Ils MUST rapporter les constats et
les limites de l’échantillon avant de proposer NCP ou NCPP.

#### Scenario: Indices lors du diagnostic

- **WHEN** le diagnostic observe des résidus ou des sources possiblement obsolètes
- **THEN** DOP MUST orienter vers NCP et DOPP vers NCPP, en préservant leur phase d’analyse en lecture seule
