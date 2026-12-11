## MODIFIED Requirements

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
