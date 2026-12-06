## MODIFIED Requirements

### Requirement: Tableau des incidents du projet
La page Incidents MUST offrir un tableau responsive limité aux projets autorisés. « En cours », sélectionné par défaut, MUST afficher tous les états sauf `RESOLVED`. « Résolus » MUST afficher uniquement `RESOLVED`. La recherche et la pagination MUST s’appliquer à l’onglet sélectionné. L’API du registre sans filtre d’onglet MUST couvrir tous les états.

#### Scenario: Consultation d’un projet
- **WHEN** un utilisateur ouvre la page Incidents d’un projet autorisé
- **THEN** l’onglet « En cours » est sélectionné et le tableau présente ses déclarations en cours avec identifiant, catégorie, résumé, état, date, responsable et nombre de preuves

#### Scenario: Consultation des incidents résolus
- **WHEN** l’utilisateur sélectionne l’onglet « Résolus »
- **THEN** il voit uniquement les déclarations résolues et le tableau revient à la première page en conservant la recherche

#### Scenario: Changement d’état d’un incident
- **WHEN** un incident change d’état et le tableau actualise ses données
- **THEN** l’incident relève de l’onglet correspondant à son nouvel état et l’onglet sélectionné reste actif
