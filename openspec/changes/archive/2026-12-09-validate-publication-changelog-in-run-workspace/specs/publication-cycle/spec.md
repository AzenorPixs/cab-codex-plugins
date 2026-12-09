## MODIFIED Requirements

### Requirement: Action Changelog à l’ouverture de Publication
CAB MUST ouvrir le Changelog éditable en première Action de l’étape 11 de chaque nouveau RUN qui peut modifier un change de sources, quel que soit le prompt, le mandat ou l’effet de livraison. CAB MUST décider à partir de la version et du périmètre Git admissible si le fichier doit être écrit. CAB MUST limiter la réservation du fichier racine au codeur et au passage actif de cette Action. CAB MUST vérifier la structure, les dates et l’index du RUN avant de mettre la publication en file.

#### Scenario: Incrément avec publication autorisée
- **WHEN** le RUN doit publier une version incrémentée
- **THEN** le fichier commence par `# Historique des versions` et le nouveau titre de version se place au-dessus des blocs en attente
- **AND** CAB vérifie le contenu et l’intègre au commit de publication.

#### Scenario: Modification sans incrément
- **WHEN** le RUN conserve la version et contient au moins un fichier source modifié admissible
- **THEN** CAB exige, sous le titre principal et avant la dernière version, un bloc `    - AAAA-MM-JJ-HH-MM - NOM-DU-CHANGE` suivi d’au moins une entrée `        * description`
- **AND** CAB prévoit la création du fichier si nécessaire, y compris si le RUN ne publie pas.

#### Scenario: Version et sources inchangées
- **WHEN** aucun incrément ni changement de source admissible n’est observé
- **THEN** CAB consigne l’Action sans écriture ni réservation du fichier.

#### Scenario: Réservation et résultat non conformes
- **WHEN** une réservation est tentée hors de l’Action Changelog active ou que le fichier ou son index diverge
- **THEN** CAB refuse la réservation ou la mise en file et conserve les preuves de la tentative.

#### Scenario: Titre selon la publication d’artefacts
- **WHEN** la nouvelle version a un plan qui construit et publie au moins un artefact
- **THEN** CAB exige le titre `## VERSION - AAAA-MM-JJ-HH-MM - Publié`
- **AND** CAB vérifie le plan de publication avant tout effet.

#### Scenario: Git seul et publication d’artefacts différée
- **WHEN** la nouvelle version est publiée uniquement dans Git ou que la publication des artefacts est différée
- **THEN** CAB exige le titre `## VERSION - AAAA-MM-JJ-HH-MM`
- **AND** les sections historiques dans les deux formats restent admissibles.

#### Scenario: Répertoire direct ou worktree isolé
- **WHEN** la Publication attend le journal indexé d’un RUN
- **THEN** CAB réserve et contrôle le journal dans le répertoire d’écriture du RUN
- **AND** CAB vérifie le journal du worktree contre l’index de session même si le journal du dépôt principal diffère.

#### Scenario: Modifier un change sans livraison

- **WHEN** un RUN a modifié les sources d’un change et n’a aucun mandat de livraison
- **THEN** l’étape 11 vérifie un bloc daté et les descriptions rédigées dans le Changelog des sources
- **AND** le traitement du Changelog n’autorise aucun commit ni envoi

## ADDED Requirements

### Requirement: Report local vérifié du Changelog

CAB MUST vérifier le Changelog des sources contre le blob du commit validé. Si la copie principale contient une ancienne préimage attestée, CAB MUST reporter le seul journal sur preuves de la révision, du reçu d’étape 11 et des octets locaux. Une édition divergente MUST être conservée et signalée. CAB MUST distinguer la preuve du Changelog du report général du worktree.

#### Scenario: Reporter un journal depuis un worktree publié

- **WHEN** le Changelog a été validé à l’étape 11 et le commit vérifié contient ces octets
- **AND** la copie principale et son index permettent de prouver que le Changelog local n’a pas d’édition distincte
- **THEN** CAB reporte les octets du Changelog et journalise leur empreinte, même si d’autres sources restent en conflit

#### Scenario: Reprendre une Action Changelog à partir de l’historique attesté

- **WHEN** le journal du RUN est exactement une ancienne copie dont la provenance est établie
- **THEN** CAB prend l’historique du commit courant comme référence à l’étape 11
- **AND** il conserve la date et l’identité déjà fournies pour la même opération

#### Scenario: Préserver une édition locale distincte

- **WHEN** le Changelog local ou son index a une édition que les préimages attestées ne permettent pas d’identifier
- **THEN** CAB conserve les octets du fichier et expose l’état de son report séparément de la publication
