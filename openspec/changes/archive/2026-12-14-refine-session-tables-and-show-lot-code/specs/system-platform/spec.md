## MODIFIED Requirements

### Requirement: Étapes et tâches du tableau des sessions

Le tableau MUST afficher les étapes validées et les tâches validées. Les nouveaux RUN MUST
employer douze étapes dans cet ordre : Initialisation, Prévol, Analyse, Cadrage,
Spécification, Lecture du skill Version, Implémentation, Vérifications, Revue,
Archivage, Statistiques et Clôture. Les RUN historiques MUST conserver le sens
de leurs onze étapes. Le propriétaire MUST pouvoir reculer. Une étape absente
MUST rester non renseignée. Les compteurs MUST venir du tasks.md canonique.

#### Scenario: Position et avancement distincts
- **WHEN** la position déclarée ou les cases du tasks.md changent
- **THEN** la projection reflète ces données et elles ne valident ni l’accusé du skill ni le gate terminal.

#### Scenario: Avancements simultanés dans des worktrees distincts
- **WHEN** deux RUN observent des états différents de tasks.md dans leurs racines d’écriture
- **THEN** CAB MUST projeter le compteur de chacun dans sa propre ligne et diffuser ses changements sans rechargement.

### Requirement: Onglets des sessions d’un projet
La page /projects/{projectId}/sessions MUST proposer les onglets Ouvertes, Archivées puis Épinglées avec la même présentation que
la page globale des sessions. Chaque onglet MUST se limiter au projet sélectionné.

Les deux vues MUST partager la présentation des tableaux Sessions. Le tableau global MUST conserver Projets en tête. Les actions restent propres à l’état de la session.

#### Scenario: Présentation des colonnes
- **WHEN** le développeur ouvre un onglet Sessions dans l’une des deux vues
- **THEN** les colonnes suivent cet ordre après Projets s’il est affiché : étoile, RUN et Session, Lot, Change, Profil, État, Étapes validées, Tâches validées, Horodatage, Durée, Coût et Actions
- **AND** les en-têtes RUN et Session, Étapes validées et Tâches validées sont rendus chacun sur deux lignes.

#### Scenario: Sessions d’un projet sélectionné
- **WHEN** le développeur ouvre la page Sessions d’un projet
- **THEN** Ouvertes est sélectionné et affiche les sessions ouvertes du projet
- **AND** Archivées affiche les sessions archivées de ce même projet

#### Scenario: Retour depuis un RUN remplacé
- **WHEN** le développeur clique sur le lien de retour aux archives dans le détail d’un RUN remplacé
- **THEN** CAB ouvre l’onglet Archivées de la page Sessions du projet correspondant

#### Scenario: Lire et actualiser les totaux d’un RUN
- **WHEN** le développeur consulte l’onglet Ouvertes ou Archivées
- **THEN** les trois dernières colonnes sont Durée, Coût et Actions
- **AND** la durée cumulée, son indicateur de complétude et le coût total correspondent à « Totale de tous les cycles » du Résumé du RUN
- **AND** la durée partielle et l’absence de mesure restent identifiables, et le coût est affiché avec quatre décimales
- **AND** CAB MUST persister ces valeurs par RUN dans la session de codage, reprendre l’historique à partir des mesures disponibles et fournir les valeurs dans Electric et dans la lecture initiale des archives
- **WHEN** CAB persiste une nouvelle mesure affectant les totaux
- **THEN** Electric actualise les cellules du RUN sans rechargement de la page

### Requirement: Progression réelle dans les tableaux Sessions

Dans les vues globale et par projet, les onglets Ouvertes, Archivées et Épinglées MUST présenter dans la colonne Étapes validées le nombre d’étapes validées et le dénominateur sur la première ligne, puis la dernière étape jouée sur la deuxième. CAB MUST fournir les mêmes données dans la lecture initiale et via Electric. Un décompte historique impossible à établir MUST apparaître comme non renseigné.

#### Scenario: Lecture et actualisation du compteur

- **WHEN** CAB enregistre la première validation d’une étape distincte
- **THEN** la première ligne est actualisée via Electric sans rechargement et la deuxième ligne indique la dernière étape jouée.

#### Scenario: Recalcul d’une étape dispensée dans un RUN clôturé

- **GIVEN** un RUN clôturé dont une étape dispensée a été validée sur preuve native
- **WHEN** CAB recalcule la projection historique
- **THEN** le passage validé est crédité dans Sessions et via Electric
- **AND** les états, reçus de clôture et épingles personnelles existantes sont conservés.

## ADDED Requirements

### Requirement: Lot et horodatage des sessions

CAB MUST conserver par RUN dans PostgreSQL le code de lot attesté du change associé et fournir la même valeur à l’API et via Electric dans les deux vues et les trois onglets. Le code est lu depuis le premier titre de niveau 1 hors bloc de code de la source de change observée. Sans code attesté, la cellule MUST rester vide.

#### Scenario: Nouveau lot attesté ou reprise historique

- **WHEN** la source corrélée du change atteste un code
- **THEN** CAB projette le code pour ce RUN et actualise la cellule Lot sans rechargement
- **AND** une autre session ou un autre RUN de la même session conserve son propre code.

#### Scenario: Date et heure dans les tableaux

- **WHEN** une session ouverte ou archivée apparaît dans un onglet Sessions
- **THEN** Horodatage affiche la date sur la première ligne, puis l’heure avec les secondes sur la deuxième, au format français et dans le fuseau du navigateur
- **AND** l’horodatage est celui de l’archivage pour une session archivée et celui de l’actualisation pour une session ouverte, y compris dans Épinglées.
