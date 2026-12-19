## MODIFIED Requirements

### Requirement: Génération du modèle DEVOPS.md

CAB MUST générer le modèle DEVOPS.md version 0.9 dans son dossier de modèles d’exécution, au démarrage si nécessaire et au moins une fois par jour de service avec échéance aléatoire et rattrapage. La fiche MUST proposer « Régénérer » aux administrateurs à côté d’« Ouvrir DEVOPS.md ». Le portail MUST servir le dernier document produit avec succès.

#### Scenario: Inventorier l’environnement

- **WHEN** la génération démarre automatiquement ou sur demande d’un administrateur
- **THEN** CAB collecte la provenance, le système, le matériel, les logiciels, les langages, les dépendances, les références de prompts et les navigateurs selon les méthodes DIU adaptées au contexte CAB
- **AND** CAB utilise les chemins et les identités POSIX d’Administration → Projets, signale les observations indisponibles et garde les sondes bornées, sans installation ni divulgation de secrets

#### Scenario: Converger après une génération

- **WHEN** le document est généré avec succès
- **THEN** CAB publie son contenu complet et recalcule le SHA-256 à partir des octets servis
- **AND** la version, la révision, les compteurs et l’horodatage sont persistés et diffusés au tableau via Electric

#### Scenario: Confirmer et actualiser après une régénération manuelle

- **WHEN** la régénération manuelle réussit et le tableau est ouvert dans un autre onglet
- **THEN** la fiche affiche une confirmation accessible
- **AND** le tableau affiche le SHA-256 du nouveau document sans rechargement, y compris si son onglet est en arrière-plan

#### Scenario: Génération interrompue ou refusée

- **WHEN** la collecte ou l’écriture échoue, ou la commande est demandée sans les droits requis
- **THEN** CAB signale l’échec ou refuse la commande et conserve le dernier document valide
- **AND** une réconciliation reprend la projection en cas d’interruption après écriture

#### Scenario: Détecter la plateforme et rendre le relevé générique
- **WHEN** CAB démarre
- **THEN** CAB MUST détecter et conserver le contexte hôte et distinguer un résultat none d’un résultat indisponible
- **AND** le modèle MUST afficher les règles de lecture de project.env, le périmètre du relevé et les sections Matériels, Logiciels, Langages, Outils de spécification et Prompts selon la hiérarchie validée

#### Scenario: Sonder le TPM dans les trois environnements
- **WHEN** le modèle est généré
- **THEN** CAB MUST distinguer le résultat TPM de l’hôte, d’un conteneur Docker local et du conteneur LXC configuré
- **AND** les sondes MUST être bornées et restituer leurs ressources
- **AND** la rubrique Docker MUST être présente quand Docker est détecté sur l’hôte, et la rubrique LXC quand son accès est configuré dans Administration → DevOps


### Requirement: Copies documentaires des projets

CAB MUST préserver les DEVOPS.md existants à la création, au rattachement et à la réconciliation. Pour un projet sans DEVOPS.md, CAB MUST créer la copie du modèle courant sous l’identité du projet. Les squelettes BUILD.md, DEVELOPMENT_MAP.md, PROJECT.md, README.md et TECHNICAL.md MUST rester sans version de modèle. Une écriture prise en charge par CAB de ces documents de projet MUST y inscrire le PROJECT_VERSION courant lorsqu’il est disponible.

#### Scenario: Copier le relevé manquant

- **WHEN** un projet admissible ne possède pas de fichier DEVOPS.md et que le modèle validé est disponible
- **THEN** CAB crée atomiquement la copie dans ce projet
- **AND** une copie déjà présente ou créée concurremment est préservée

#### Scenario: Éditer un document de projet

- **WHEN** un document issu d’un des cinq squelettes est édité dans le projet par un parcours CAB et que sa version de projet est valide
- **THEN** le document édité porte cette version et le squelette fourni reste sans version

#### Scenario: Utiliser une référence et inventorier le projet
- **WHEN** CAB crée ou actualise explicitement le relevé d’un projet
- **THEN** le relevé MUST conserver le SHA-256 des octets du modèle général persistant qui ont servi de référence
- **AND** CAB MUST analyser les manifestes, verrous et métadonnées locales JavaScript et Python du projet sous son identité
- **AND** le modèle général MUST uniquement documenter les entrées de ces inventaires

#### Scenario: Comparer la référence sans écraser un relevé
- **WHEN** le relevé est consulté après un changement du modèle
- **THEN** CAB MUST exposer la comparaison entre l’empreinte de référence et celle du modèle courant
- **AND** CAB MUST distinguer les fichiers historiques sans référence et préserver leur contenu lors d’un enrichissement explicite


## ADDED Requirements

### Requirement: Paramètres DevOps des bancs et des bases de test

CAB MUST proposer aux administrateurs les paramètres LXC et PostgreSQL de test dans Administration → DevOps. CAB MUST protéger les secrets et ajouter les seules affectations manquantes aux projets admissibles sous leur identité.

#### Scenario: Appliquer les valeurs configurées
- **WHEN** un projet est créé, rattaché ou réconcilié
- **THEN** CAB MUST ajouter les paramètres LXC configurés et les paramètres PostgreSQL configurés lorsque PROJECT_DB déclare PostgreSQL
- **AND** CAB MUST préserver les valeurs existantes et refuser un conflit d’écriture ou de destination de secret

#### Scenario: Décrire les provenances
- **WHEN** un modèle ou un relevé de projet décrit un banc ou une connexion
- **THEN** CAB MUST afficher la provenance et les noms de variables applicables et garder les valeurs d’authentification hors du document et des projections publiques

