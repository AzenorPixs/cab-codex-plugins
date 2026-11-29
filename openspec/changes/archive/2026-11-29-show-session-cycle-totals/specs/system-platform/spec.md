## MODIFIED Requirements

### Requirement: Onglets des sessions d’un projet
La page /projects/{projectId}/sessions MUST proposer les onglets Ouvertes puis
Archivées avec la même présentation que la page globale des sessions. Les deux
onglets MUST réutiliser les tableaux du projet sélectionné.

Les deux tableaux MUST présenter dans le même ordre RUN / Session, Change,
Profil, État, Étape, Tâches réalisées, Actualisations ou Archivage selon
l’onglet, Durée, Coût et Actions. Le tableau global MUST conserver sa colonne
Projets en tête. Les actions restent propres à l’état de la session.

La durée cumulée, son indicateur de complétude et le coût total MUST
correspondre à la ligne « Totale de tous les cycles » du Résumé du RUN.
CAB MUST persister ces valeurs par RUN dans la session de codage, les inclure
dans la projection Electric des sessions et les fournir à la lecture initiale
des archives. Les données historiques MUST être reprises par la projection
des mesures disponibles. La durée partielle et l’absence de mesure MUST
rester identifiables. Le coût MUST être affiché avec quatre décimales.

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
- **AND** les valeurs affichées correspondent au Résumé du RUN
- **WHEN** CAB persiste une nouvelle mesure affectant les totaux
- **THEN** Electric actualise les cellules du RUN sans rechargement de la page
