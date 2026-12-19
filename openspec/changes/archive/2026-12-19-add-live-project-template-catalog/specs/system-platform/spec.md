## ADDED Requirements

### Requirement: Catalogue vivant des modèles locaux d’un projet

CAB MUST proposer Modèles à l’adresse `/projects/<PROJECT>/templates` et y présenter les fichiers correspondant au catalogue générique qui existent à la racine du projet. La table PostgreSQL des projets MUST stocker leurs SHA-256 et une projection Electric filtrée MUST diffuser les métadonnées à leurs seuls lecteurs autorisés.

#### Scenario: Consulter et suivre un fichier local

- **WHEN** un lecteur du projet ouvre Modèles et qu’un fichier correspondant est créé, modifié, remplacé ou supprimé
- **THEN** la ligne est ajoutée, mise à jour ou retirée sans rechargement et son empreinte porte sur les octets du projet
- **AND** un fichier quasi vide reste ouvrable et les licences restent exclues
- **AND** Electric transmet uniquement les métadonnées du projet autorisé

### Requirement: Provisionnement et synchronisation des documents d’un projet

CAB MUST créer BUILD.md, PROJECT.md, TECHNICAL.md, README.md et DEVELOPMENT_MAP.md depuis les squelettes génériques lorsqu’ils manquent. CAB MUST synchroniser AGENTS.md et .gitignore et dériver CODING_RULES.md à partir des modèles effectifs.

#### Scenario: Créer ou réconcilier un projet

- **WHEN** CAB crée ou réconcilie un projet admissible
- **THEN** CAB crée de façon exclusive les seuls squelettes manquants
- **AND** CAB compare AGENTS.md au modèle rendu avec l’identité du projet et le réactualise en cas de divergence
- **AND** CAB compare et synchronise .gitignore avec les octets du modèle générique
- **AND** une cartographie DEVELOPMENT_MAP.md existante reste la source de vérité
- **AND** CAB conserve les sections de CODING_RULES.md dont les variables de publication correspondent à PROJECT_LANGUAGES
- **AND** CAB conserve uniquement le socle introductif de CODING_RULES.md en l’absence de correspondance

#### Scenario: Modifier la source administrative

- **WHEN** AGENTS.md, .gitignore, CODING_RULES.md ou ses variables de publication changent dans le catalogue générique
- **THEN** CAB recalcule les documents dérivés des projets concernés
- **AND** CAB préserve une révision locale divergente avant remplacement

## MODIFIED Requirements

### Requirement: Copies documentaires des projets

CAB MUST fournir un DEVOPS.md dérivé du modèle courant sous l’identité du projet. Les squelettes BUILD.md, DEVELOPMENT_MAP.md, PROJECT.md, README.md et TECHNICAL.md MUST rester sans version de modèle. Une écriture prise en charge par CAB de ces squelettes édités MUST inscrire PROJECT_VERSION lorsqu’il est disponible.

#### Scenario: Copier le relevé manquant

- **WHEN** un projet admissible ne possède pas de fichier DEVOPS.md et que le modèle validé est disponible
- **THEN** CAB crée atomiquement le relevé personnalisé
- **AND** CAB conserve le SHA-256 de son résultat dans la table PostgreSQL des projets et le SHA-256 exact du modèle utilisé

#### Scenario: Éditer un document de projet

- **WHEN** un document issu d’un des cinq squelettes est édité dans le projet par un parcours CAB et que sa version de projet est valide
- **THEN** le document édité porte cette version et le squelette fourni reste sans version

#### Scenario: Utiliser une référence et inventorier le projet

- **WHEN** le modèle DEVOPS.md générique ou une entrée des inventaires locaux change
- **THEN** CAB régénère sans intervention les relevés des projets concernés
- **AND** CAB analyse les manifestes, verrous et métadonnées locales JavaScript et Python sous l’identité du projet
- **AND** le modèle générique documente les entrées de ces inventaires
- **AND** CAB conserve l’introduction locale et les passages libres autour du bloc géré

#### Scenario: Détecter une modification locale ou externe de DEVOPS.md

- **WHEN** un éditeur ou un outil externe, tel que DIU, modifie le DEVOPS.md d’un projet
- **THEN** CAB compare l’empreinte sur disque à la dernière empreinte qu’il a écrite et stockée dans la table PostgreSQL des projets
- **AND** CAB conserve la révision externe et régénère le relevé sur l’événement avec contrôle de concurrence
- **AND** CAB enregistre l’empreinte du résultat, la diffuse via Electric et évite une nouvelle régénération sur son propre événement

#### Scenario: Comparer la référence sans écraser un relevé

- **WHEN** la fiche du projet est consultée pendant la réconciliation
- **THEN** CAB expose son empreinte et la référence générique effectivement utilisée
- **AND** CAB distingue un document historique et en préserve le contenu lorsqu’il ajoute son bloc géré
