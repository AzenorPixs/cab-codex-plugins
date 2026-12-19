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

#### Scenario: Restaurer la hiérarchie d’un relevé existant

- **WHEN** CAB crée un relevé ou réconcilie un relevé historique ou en mode inventory
- **THEN** le relevé reprend la hiérarchie complète du modèle générique et insère les inventaires JavaScript et Python sous leurs rubriques parentes
- **AND** CAB sauvegarde l’ancien document, conserve le texte libre dans Notes locales et publie le nouveau SHA-256
- **AND** CAB laisse un document au bloc ambigu intact et affiche son état de conflit
- **AND** une réconciliation suivante conserve les notes et évite les doublons

#### Scenario: Insérer les observations de compilation Python

- **WHEN** le collecteur de compilation retourne son titre historique et les observations d’outils
- **THEN** CAB insère les observations dans Langages → Python → Outils de compilation et conserve ce titre de rubrique unique
- **AND** CAB reprend un bloc existant affecté même si son modèle de référence est inchangé
- **AND** CAB sauvegarde le document précédent et conserve les notes locales

### Requirement: Catalogue vivant des modèles locaux d’un projet

CAB MUST proposer Modèles à l’adresse `/projects/<PROJECT>/templates` et y présenter les fichiers correspondant au catalogue générique qui existent à la racine du projet. La table PostgreSQL des projets MUST stocker leurs SHA-256 et une projection Electric filtrée MUST diffuser les métadonnées à leurs seuls lecteurs autorisés.

#### Scenario: Consulter et suivre un fichier local

- **WHEN** un lecteur du projet ouvre Modèles et qu’un fichier correspondant est créé, modifié, remplacé ou supprimé
- **THEN** la ligne est ajoutée, mise à jour ou retirée sans rechargement et son empreinte porte sur les octets du projet
- **AND** un fichier quasi vide reste ouvrable et les licences restent exclues
- **AND** Electric transmet uniquement les métadonnées du projet autorisé

#### Scenario: Ouvrir une fiche de modèle du projet

- **WHEN** le lecteur clique sur le nom d’un modèle du projet
- **THEN** CAB ouvre une fiche dédiée dans la zone principale avec le parcours d’ouverture du catalogue générique et un moyen de revenir au tableau
- **AND** la navigation des sections conserve les niveaux de titres Markdown y compris sous les manifestes JavaScript
- **AND** le menu du projet propose l’accès Modèles et l’ancienne route DEVOPS renvoie à la fiche DEVOPS du projet

#### Scenario: Ouvrir les documents volumineux du projet

- **WHEN** un projet possède DEVELOPMENT_MAP.md ou TECHNICAL.md sous forme d’un fichier régulier UTF-8 d’au plus 2 Mio
- **THEN** CAB l’inclut dans le catalogue et ouvre le contenu intégral sous la même limite
- **AND** CAB conserve les contrôles d’accès et la protection contre les liens
