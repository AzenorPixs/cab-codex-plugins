## MODIFIED Requirements

### Requirement: Suppression d’un projet depuis sa configuration

La carte Configuration MUST proposer aux administrateurs une corbeille à gauche du bouton de modification. La purge CAB MUST être sélectionnée pour accéder à la confirmation. La suppression du dossier MUST être facultative. Le serveur MUST exiger une confirmation définitive liée à la sélection et à l’état courant du projet.

#### Scenario: Présentation cohérente des actions de configuration

- **WHEN** la carte Configuration présente les actions Modifier et Supprimer
- **THEN** la corbeille MUST être placée à gauche du stylo. Les deux pictogrammes MUST avoir les mêmes dimensions et utiliser une présentation sans cadre apparent.

#### Scenario: Sélection et récapitulatif

- **WHEN** l’administrateur active la corbeille
- **THEN** CAB MUST présenter les deux cases décochées et les boutons Valider et Annuler. Valider MUST rester désactivé tant que la purge CAB est décochée, puis ouvrir une seconde fenêtre qui récapitule le projet, les effets sélectionnés et le chemin absolu du dossier si celui-ci est concerné.

#### Scenario: Annulation ou confirmation manquante

- **WHEN** l’administrateur annule à l’une des deux étapes ou la confirmation définitive est absente
- **THEN** CAB MUST conserver toutes les données du projet et son dossier

#### Scenario: Purge des données CAB

- **WHEN** l’administrateur confirme la purge CAB seule
- **THEN** CAB MUST retirer le projet du catalogue et effacer ses données et relations, notamment ses changes, ses sessions et ses RUN, tout en préservant son dossier et les données des autres projets

#### Scenario: Purge des données CAB et suppression du dossier

- **WHEN** l’administrateur confirme les deux choix et les vérifications sont satisfaites
- **THEN** CAB MUST aussi effacer récursivement la racine enregistrée, sans suivre les liens symboliques ni supprimer le contenu d’un montage ou d’un autre projet

#### Scenario: Projet ou racine protégés

- **WHEN** une activité CAB reste en cours, un effet est indéterminé, des relations étrangères sont menacées, l’état confirmé a changé ou la racine demandée est dangereuse ou hors du dossier de projets configuré
- **THEN** CAB MUST refuser l’effet concerné et indiquer son motif
