## ADDED Requirements

### Requirement: Vérification du portail installé pour les compteurs du projet

Le paquet Debian de CAB MUST servir ensemble le frontend de l’Overview et
le runtime qui projette les compteurs. Après installation, la version
active MUST permettre de vérifier l’affichage des quatre valeurs du projet.

#### Scenario: Installation après une publication Git
- **GIVEN** la révision qualifiée de l’Overview
- **WHEN** la livraison du paquet et son activation sont vérifiées
- **THEN** le portail servi permet d’ouvrir l’Overview sur un projet et d’y lire les quatre compteurs projetés.
