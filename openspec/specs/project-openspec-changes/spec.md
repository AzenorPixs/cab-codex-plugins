# project-openspec-changes Specification

## Purpose

Permettre aux utilisateurs de consulter les changes ouverts et archivés d’un
projet dans CAB. Le catalogue PostgreSQL reflète les déclarations locales
OpenSpec et alimente les mises à jour de l’interface via Electric.

## Requirements

### Requirement: Catalogue des changes par projet
CAB MUST présenter la page Changes avec Ouverts par défaut puis Archivés. Chaque
ligne MUST afficher l’identifiant, le titre disponible, les tâches, la dernière
modification et l’action Actualiser. Une archive MUST afficher sa date
d’archivage. Le tri MUST placer les modifications récentes en premier.

#### Scenario: Affichage du projet sélectionné
- **WHEN** un utilisateur autorisé visite Changes
- **THEN** la vue charge les données du projet depuis la table changes
- **AND** seules les lignes de l’onglet sélectionné sont affichées, de la modification la plus récente à la plus ancienne

### Requirement: Projection OpenSpec en direct
CAB MUST réconcilier les déclarations OpenSpec à l’ajout du projet, lors des
modifications et des archivages, ainsi qu’à un créneau aléatoire quotidien.
La source OpenSpec MUST prévaloir et Electric MUST diffuser les mutations
des seules données publiques du projet autorisé.

#### Scenario: Archivage pendant la consultation
- **WHEN** un change est archivé par une session de codage
- **THEN** la ligne quitte Ouverts et apparaît dans Archivés sans rechargement

#### Scenario: Données indisponibles
- **WHEN** la lecture des sources est incomplète
- **THEN** CAB conserve la dernière projection complète et signale l’échec

#### Scenario: Archive publiée depuis un worktree absente du dossier principal
- **WHEN** la déclaration locale est absente et qu’une livraison CAB vérifiée atteste l’archive d’un change publiée depuis un worktree
- **THEN** CAB vérifie les empreintes des fichiers de l’archive dans le commit publié et projette le change et ses tâches sans écrire dans le dossier principal
- **AND** CAB utilise la déclaration locale si elle existe.

#### Scenario: Contrôle de version d’un RUN isolé
- **WHEN** le codeur confirme le contrôle de version d’un RUN disposant d’un worktree
- **THEN** CAB vérifie la déclaration OpenSpec dans le répertoire d’écriture du RUN et enregistre le chemin relatif du document.
- **AND** la réservation des fichiers publics vérifie le contenu et le mode Git dans le répertoire où le RUN les modifie.

#### Scenario: Tâches d’une archive vérifiée après requalification
- **WHEN** la révision globale du RUN a changé après l’archivage, mais que l’archive est attestée et sélectionnée dans la livraison Git vérifiée
- **THEN** CAB projette les tâches dont le fichier et l’empreinte concordent dans le commit livré
- **AND** CAB refuse la projection de secours si les tâches sont absentes du plan Git, si leur fichier a divergé ou si aucune tâche n’est déclarée.

#### Scenario: Publication avec déplacement automatique attesté
- **WHEN** CAB a vérifié la livraison et les empreintes de l’archive déplacée du change
- **THEN** CAB MUST projeter les tâches du commit même si la copie principale ne contient pas l’archive et qu’aucune réconciliation manuelle n’a été nécessaire
- **AND** CAB MUST conserver cette observation après retrait du worktree.

#### Scenario: Archive publiée par un autre RUN du même change
- **GIVEN** un RUN clôturé dont la livraison propre n’atteste aucune archive
- **WHEN** une livraison du même projet et du même change atteste les fichiers de l’archive
- **THEN** CAB MUST projeter les tâches vérifiées de ce commit et identifier le RUN éditeur et sa livraison
- **AND** CAB MUST conserver les protections, les reçus et la validation propres au RUN consulté.

#### Scenario: Archive étrangère ou preuve absente
- **WHEN** l’archive candidate relève d’un autre projet ou change, ou que son fichier et ses preuves ne concordent pas
- **THEN** CAB MUST exclure cette source et signaler l’absence de preuve si aucune archive admissible n’est disponible.

### Requirement: Empreintes des fichiers et actualisation ciblée
CAB MUST comparer les hashes par fichier pour proposal.md, design.md,
tasks.md, .openspec.yaml, les spécifications du change et STATISTICS.md
lorsqu’ils existent. Une actualisation manuelle MUST relire le seul
identifiant OpenSpec visé et réconcilier les données affichées.

#### Scenario: Nouveau contenu et réconciliation
- **WHEN** le contenu d’un fichier surveillé change ou qu’un fichier est ajouté ou retiré
- **THEN** CAB met à jour la projection et la date de modification

#### Scenario: Horodatage seul
- **WHEN** le contenu surveillé reste identique et que le change ne passe pas en archive
- **THEN** CAB conserve la date de modification et la place relative de la ligne

### Requirement: Actualisation par icône dans les listes de changes
Les onglets Ouverts et Archivés MUST afficher une icône accessible pour
l’action Actualiser. Pendant la demande l’icône MUST indiquer l’état occupé,
tourner si les préférences de mouvement le permettent et bloquer un nouvel appel.

#### Scenario: Demande en cours
- **WHEN** l’utilisateur active l’icône d’une ligne
- **THEN** CAB lance l’actualisation et indique l’état occupé jusqu’au retour

### Requirement: Fiche d’un change OpenSpec
L’identifiant de chaque ligne MUST ouvrir une fiche pleine largeur sous
/projects/{projectId}/changes/{changeId}. La fiche MUST afficher les données
disponibles du change et de la source sélectionnée dans PostgreSQL. Les sessions
associées MUST être accessibles par leurs propres liens.

#### Scenario: Archives homonymes
- **WHEN** deux archives partagent un identifiant et l’utilisateur ouvre une de leurs lignes
- **THEN** la fiche affiche les données et empreintes de cette source précise

#### Scenario: Périmètre du projet
- **WHEN** un utilisateur demande le change d’un projet auquel il ne peut pas accéder
- **THEN** CAB refuse la demande de données

### Requirement: Épinglage personnel des changes

CAB MUST permettre à un compte autorisé d’épingler une source OpenSpec depuis le catalogue de son projet. CAB MUST diffuser uniquement les épingles de ce compte dans le projet autorisé.

#### Scenario: Consulter et modifier les épingles

- **WHEN** le compte consulte Ouverts, Archivés ou Épinglés
- **THEN** CAB MUST afficher l’étoile et permettre l’épinglage ou le désépinglage
- **AND** Épinglés MUST réunir les changes ouverts et archivés épinglés par le compte, avec recherche et pagination.

#### Scenario: Conservation et isolation

- **WHEN** le compte recharge la page ou que son change rejoint une archive attestée
- **THEN** CAB MUST conserver l’épingle
- **AND** l’épingle MUST rester indépendante des autres comptes et des archives homonymes.

#### Scenario: Projet inaccessible

- **WHEN** un compte hors du périmètre demande les épingles d’un projet
- **THEN** CAB MUST refuser l’accès à leur lecture et à leur modification.
