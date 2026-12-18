## MODIFIED Requirements

### Requirement: Action Changelog à l’ouverture de Publication
CAB MUST ouvrir Changelog en première Action de l’étape 11 des nouveaux RUN de codage. CAB MUST décider à partir de la version et du périmètre Git admissible si le fichier doit être écrit. CAB MUST limiter la réservation du fichier racine au codeur et au passage actif de cette Action. CAB MUST vérifier la structure, les dates et l’index du RUN avant de mettre la publication en file.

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
