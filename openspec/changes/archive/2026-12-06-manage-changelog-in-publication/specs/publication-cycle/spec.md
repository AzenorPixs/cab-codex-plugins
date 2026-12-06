## MODIFIED Requirements

### Requirement: Projet immuable pendant Publication et Clôture
CAB MUST figer les sources avant publication. Les constructions MUST utiliser un espace isolé et conserver les artefacts hors des sources. Publication et Clôture MUST préserver le code et les spécifications. La première Action de Publication peut modifier le seul `CHANGELOG.md` racine, avant le gel. Pour le nouveau profil, la Clôture peut écrire localement les rapports statistiques.

#### Scenario: Remédiation nécessitant une correction
- **WHEN** un build échoue et une modification de source est nécessaire
- **THEN** une nouvelle itération de travail est ouverte avant écriture et les reçus et durées précédents sont conservés.

## ADDED Requirements

### Requirement: Action Changelog à l’ouverture de Publication
CAB MUST ouvrir Changelog en première Action de l’étape 11 des nouveaux RUN de codage. CAB MUST décider à partir de la version et du périmètre Git admissible si le fichier doit être écrit. CAB MUST limiter la réservation du fichier racine au codeur et au passage actif de cette Action. CAB MUST vérifier la structure, les dates et l’index du RUN avant de mettre la publication en file.

#### Scenario: Incrément avec publication autorisée
- **WHEN** le RUN doit publier une version incrémentée
- **THEN** le fichier commence par `# Historique des versions` et le nouveau titre `## VERSION - AAAA-MM-JJ-HH-MM` se place au-dessus des blocs en attente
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

### Requirement: Rédaction assistée et reprise du journal
Le LLM MUST rédiger à partir du diff et des preuves et consulter les spécifications archivées si nécessaire. CAB MUST conserver la preuve de la même tentative et MUST refuser toute publication sur preuve absente ou divergente.

#### Scenario: Journal historique hors format
- **WHEN** une écriture est nécessaire et que le fichier existant est hors format
- **THEN** CAB demande au LLM sa remise en conformité avec conservation des informations historiques établies.
