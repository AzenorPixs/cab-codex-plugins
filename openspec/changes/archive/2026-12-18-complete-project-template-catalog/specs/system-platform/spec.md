## MODIFIED Requirements

### Requirement: Espace Modèles
CAB MUST proposer Modèles vers `/templates` entre DevOps et Projets. La page MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout. La colonne MUST présenter les modèles du catalogue et le lien Licences à son emplacement dans la navigation. Le menu horizontal MUST commencer par une Maison vers `/templates`.

#### Scenario: Accueil et navigation
- **WHEN** l’utilisateur ouvre `/templates`
- **THEN** la Maison est le seul lien horizontal
- **AND** les liens latéraux ouvrent leur fiche, y compris après un rechargement direct

#### Scenario: Fiches simples
- **WHEN** l’utilisateur ouvre un modèle en lecture seule
- **THEN** la fiche conserve la colonne gauche, affiche le nom du fichier et le lien Maison

#### Scenario: Accès aux licences
- **WHEN** l’utilisateur sélectionne Licences dans la colonne latérale, ou charge directement `/templates/licenses`
- **THEN** la fiche Licences s’affiche dans l’espace Modèles
- **AND** un accès à `/templates/license` redirige vers `/templates/licenses`

### Requirement: Consultation des modèles distribués
CAB MUST lire les modèles du dossier distribué et le document DEVOPS.md généré. Les fiches MUST afficher les sections dans l’ordre du fichier, avec des onglets après la Maison. Pour les modèles éditables, les administrateurs MUST pouvoir éditer chaque section et enregistrer avec « Enregistrer le Modèle ». Le bouton « Ouvrir <Nom du Modèle> » MUST ouvrir le document complet, y compris les modifications de sections en cours, dans une vue éditable par les administrateurs pour les modèles éditables.

#### Scenario: Rubriques Markdown
- **WHEN** l’utilisateur ouvre `/templates/agents.md`, `/templates/coding_rules.md` ou `/templates/devops.md`
- **THEN** les titres et sous-titres génèrent les groupes d’onglets avec la même hiérarchie que les prompts
- **AND** le panneau commence par la ligne de titre Markdown source, suivie du texte propre à la section sélectionnée, à chaque profondeur

#### Scenario: Rubriques de gitignore
- **WHEN** l’utilisateur ouvre `/templates/.gitignore`
- **THEN** les titres des blocs de commentaires génèrent les onglets
- **AND** le panneau affiche le bloc de commentaires du titre source, suivi des motifs d’exclusion correspondants

#### Scenario: Enregistrer un exemple de projet
- **WHEN** un administrateur enregistre une modification depuis les sections ou la vue intégrale
- **THEN** CAB enregistre le document complet dans son état persistant et le sert au prochain chargement
- **AND** les autres sections sans modification et le modèle d’origine du paquet restent intacts

#### Scenario: Révision concurrente
- **WHEN** un administrateur enregistre à partir d’une empreinte qui ne correspond plus au modèle courant
- **THEN** CAB refuse l’écriture et l’éditeur conserve le brouillon

#### Scenario: Droits sur les modèles
- **WHEN** un acteur authentifié sans droit d’administration demande une écriture
- **THEN** CAB refuse la requête et conserve le modèle courant

### Requirement: Tableau du catalogue des modèles de projet

Sur `/templates`, CAB MUST afficher les fichiers modèles de la racine du dossier distribué et le DEVOPS.md généré, dans l’ordre du menu latéral. Le tableau MUST présenter Nom, Révision, Version, Mots, Tokens, Horodatage et Actions, avec un tiret pour les versions absentes. Le nom MUST ouvrir la fiche sur une seule ligne, dans une colonne ajustée au plus long nom. Les licences et leur page MUST être exclues du tableau.

#### Scenario: Consulter la liste des modèles

- **WHEN** un utilisateur authentifié ouvre l’accueil des modèles
- **THEN** les noms ouvrent leurs fiches, dans l’ordre du menu
- **AND** la révision reprend la présentation des Prompts avec une empreinte complète au survol
- **AND** la version existante est affichée telle qu’elle est déclarée
- **AND** les mots et tokens estimés suivent les conventions des Mandats
- **AND** la dernière modification connue suit la présentation des Sessions

### Requirement: Édition depuis le catalogue de modèles

Pour chacun des modèles éditables AGENTS.md, CODING_RULES.md et .gitignore, CAB MUST afficher aux administrateurs deux actions sous forme d’icônes avec libellés accessibles, qui ouvrent chacune un overview depuis le tableau.

#### Scenario: Éditer les métadonnées

- **WHEN** un administrateur ouvre Éditer les métadonnées et enregistre une version valide
- **THEN** CAB enregistre la version dans le document sous forme de déclaration Markdown ou de commentaire pour `.gitignore`
- **AND** les autres métadonnées de l’overview restent consultables en lecture seule

#### Scenario: Éditer le document intégral

- **WHEN** un administrateur active Éditer dans le tableau
- **THEN** CAB ouvre l’éditeur du document intégral dans un overview
- **AND** les variables de publication existantes de `CODING_RULES.md` sont préservées

#### Scenario: Conflit de révision et accès en écriture

- **WHEN** une écriture administrative utilise une révision devenue obsolète
- **THEN** CAB refuse l’écriture et conserve le brouillon dans l’overview
- **AND** un compte authentifié sans droit d’administration ne voit pas ces actions et ne peut pas écrire par l’API

### Requirement: Distribution Debian des modèles de projet

Le paquet Debian CAB MUST fournir les modèles statiques du projet `template` à partir de leurs copies versionnées dans `integrations/templates/`. Il MUST les installer dans `/usr/share/cab/templates/` sous leurs noms d'origine et avec leur contenu intact.

#### Scenario: Installation du paquet CAB

- **WHEN** le paquet Debian CAB est installé ou mis à jour
- **THEN** `AGENTS.md`, `CODING_RULES.md`, `.gitignore` et les cinq squelettes de documentation sont lisibles dans `/usr/share/cab/templates/`
- **AND** les répertoires `/usr/share/cab/prompts/` et `/usr/share/cab/mandats/` conservent leurs emplacements.

## ADDED Requirements

### Requirement: Génération du modèle DEVOPS.md

CAB MUST générer le modèle DEVOPS.md version 0.8 dans son dossier de modèles d’exécution, au démarrage si nécessaire et au moins une fois par jour de service avec échéance aléatoire et rattrapage. La fiche MUST proposer « Régénérer » aux administrateurs à côté d’« Ouvrir DEVOPS.md ». Le portail MUST servir le dernier document produit avec succès.

#### Scenario: Inventorier l’environnement

- **WHEN** la génération démarre automatiquement ou sur demande d’un administrateur
- **THEN** CAB collecte la provenance, le système, le matériel, les logiciels, les langages, les dépendances, les références de prompts et les navigateurs selon les méthodes DIU adaptées au contexte CAB
- **AND** CAB utilise les chemins et les identités POSIX d’Administration → Projets, signale les observations indisponibles et garde les sondes bornées, sans installation ni divulgation de secrets

#### Scenario: Converger après une génération

- **WHEN** le document est généré avec succès
- **THEN** CAB publie son contenu complet et recalcule le SHA-256 à partir des octets servis
- **AND** la version, la révision, les compteurs et l’horodatage sont persistés et diffusés au tableau via Electric

#### Scenario: Génération interrompue ou refusée

- **WHEN** la collecte ou l’écriture échoue, ou la commande est demandée sans les droits requis
- **THEN** CAB signale l’échec ou refuse la commande et conserve le dernier document valide
- **AND** une réconciliation reprend la projection en cas d’interruption après écriture

### Requirement: Copies documentaires des projets

CAB MUST préserver les DEVOPS.md existants à la création, au rattachement et à la réconciliation. Pour un projet sans DEVOPS.md, CAB MUST créer la copie du modèle courant sous l’identité du projet. Les squelettes BUILD.md, DEVELOPMENT_MAP.md, PROJECT.md, README.md et TECHNICAL.md MUST rester sans version de modèle. Une écriture prise en charge par CAB de ces documents de projet MUST y inscrire le PROJECT_VERSION courant lorsqu’il est disponible.

#### Scenario: Copier le relevé manquant

- **WHEN** un projet admissible ne possède pas de fichier DEVOPS.md et que le modèle validé est disponible
- **THEN** CAB crée atomiquement la copie dans ce projet
- **AND** une copie déjà présente ou créée concurremment est préservée

#### Scenario: Éditer un document de projet

- **WHEN** un document issu d’un des cinq squelettes est édité dans le projet par un parcours CAB et que sa version de projet est valide
- **THEN** le document édité porte cette version et le squelette fourni reste sans version
