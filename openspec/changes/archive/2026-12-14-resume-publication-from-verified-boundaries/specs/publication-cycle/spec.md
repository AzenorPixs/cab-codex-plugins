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

#### Scenario: Plan Changelog après un rapprochement attesté

- **WHEN** la reprise d’un RUN a rapproché son brouillon avec le journal d’une livraison attestée du projet
- **THEN** CAB MUST recalculer le plan du Changelog à partir de cette preuve et vérifier l’historique rapproché, même si la liste des chemins admissibles reste identique
- **AND** CAB MUST refuser l’utilisation d’un plan antérieur à la preuve de rapprochement

#### Scenario: Livraison ultérieure avant clôture

- **WHEN** une autre livraison attestée du projet fait avancer le journal d’un RUN déjà rapproché qui conserve sa version
- **THEN** CAB MUST permettre un nouvel aperçu de rapprochement sur le même RUN et vérifier les reçus, la progression de tête et le brouillon exact
- **AND** CAB MUST renouveler les preuves courantes avant clôture, sans répéter la livraison, le retrait ou le déploiement déjà attestés

#### Scenario: Brouillon réconcilié après expiration du bail et avance de la branche

- **WHEN** le même RUN présente une preuve de reprise du brouillon et de l’historique publié sur la tête courante
- **THEN** CAB MUST valider que le journal candidat conserve les deux contributions, rattacher le plan à la tête attestée et conserver l’identifiant du brouillon
- **AND** un changement du brouillon, de l’historique ou de la tête MUST invalider l’aperçu avant toute publication

### Requirement: Reprise après interblocage sur un commit attesté

CAB MUST vérifier le commit, le tag, la version, les références distantes et l’absence d’étape aval émise avant d’autoriser la reprise d’une livraison concurrente interrompue par 40P01. La continuation MUST préserver le RUN, le reçu, le commit et les étapes achevées.

#### Scenario: Interruption avant le premier effet aval

- **GIVEN** une livraison UNKNOWN dont le commit et l’alignement de version sont attestés
- **WHEN** CAB vérifie le reçu d’interruption 40P01, l’absence de dispatch aval et la concordance des références
- **THEN** la reprise autorisée poursuit les étapes aval avec le commit d’origine sans recréer de livraison.

#### Scenario: Effet aval non écarté

- **WHEN** une étape aval a été ouverte ou une référence diverge
- **THEN** CAB refuse la continuation et conserve le reçu incertain.

#### Scenario: Paquet et forges déjà vérifiés avant retrait de l’index

- **WHEN** le même reçu de livraison atteste le commit, le tag et toutes les étapes amont, et que le retrait de l’index n’a pas été émis
- **THEN** CAB MUST proposer et reprendre le seul retrait natif après vérification des préimages et des réservations
- **AND** CAB MUST conserver les preuves amont et attester la fin sur le même reçu sans rejouer le commit, les publications ou les constructions

#### Scenario: Retrait déjà attesté ou indéterminé

- **WHEN** le retrait est déjà attesté mais que la livraison attend sa preuve finale
- **THEN** CAB MUST reprendre uniquement l’attestation sur des preuves concordantes
- **AND** un retrait ou un effet aval indéterminé MUST rester protégé jusqu’à sa réconciliation
