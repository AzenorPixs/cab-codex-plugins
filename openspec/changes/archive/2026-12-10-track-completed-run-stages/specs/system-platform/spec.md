## ADDED Requirements

### Requirement: Progression réelle dans les tableaux Sessions
Dans les vues globale et par projet, les onglets Ouvertes, Archivées et Épinglées MUST présenter dans la colonne Étape le nombre d’étapes réalisées et le dénominateur sur la première ligne, puis la dernière étape jouée sur la deuxième. CAB MUST fournir les mêmes données dans la lecture initiale et via Electric. Un décompte historique impossible à établir MUST apparaître comme non renseigné.

#### Scenario: Lecture et actualisation du compteur
- **WHEN** CAB enregistre la première réussite d’une étape distincte
- **THEN** la première ligne est actualisée via Electric sans rechargement et la deuxième ligne indique la dernière étape jouée.

### Requirement: Épingle automatique des archives incomplètes
Lors de la création d’une archive de session au décompte vérifiable inférieur au dénominateur, CAB MUST créer une épingle personnelle pour le propriétaire dans la même transaction. CAB MUST appliquer cette règle aux archives vérifiables lors de la première reprise historique et conserver les autres épingles personnelles.

#### Scenario: Archivage d’un RUN partiel
- **WHEN** le RUN est archivé avec dix étapes terminées sur douze
- **THEN** il apparaît avec une étoile active dans Archivées et dans Épinglées pour son propriétaire.

#### Scenario: Désépinglage après archivage
- **WHEN** le propriétaire désépingle une archive incomplète
- **THEN** la relecture du reçu d’archivage conserve ce choix.
