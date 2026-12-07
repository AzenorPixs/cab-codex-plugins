## ADDED Requirements

### Requirement: Profil TED pour le frontend du paquet CAB

TED MUST accepter les sources frontend cadrées seules ou avec les chemins Python du paquet CAB. Il MUST vérifier le manifeste, les charges utiles installées et le build Web de référence. Le build du candidat MUST s’exécuter dans l’atelier du RUN. CAB MUST lier ses ressources Web et son runtime Python à la même révision avant qualification, revue et report.

#### Scenario: Modification mixte des Incidents

- **WHEN** la version installée correspond aux sources et les chemins cadrés concernent le frontend et l’API des incidents
- **THEN** TED admet une copie privée contenant les deux parties et les essais navigateur utilisent le build et le runtime du même candidat

#### Scenario: Divergence et restauration

- **WHEN** le build ou un fichier de la copie diverge de l’empreinte retenue
- **THEN** CAB refuse la poursuite et préserve le paquet installé
- **AND** la restauration et le report utilisent les preuves du RUN et les réservations applicables

### Requirement: Prévisualisation et état de l’hôte sous TED

Le prévol frontend TED MUST indiquer l’adresse de prévisualisation sur l’hôte et la version du portail installé. L’aperçu MUST être limité aux utilisateurs autorisés et lié à une recette réussie de la révision affichée. Un repli MUST indiquer que les essais portent sur l’atelier et que le portail sert le paquet installé. CABU MUST attester séparément la mise en service générale.

#### Scenario: Rendu d’une recette disponible

- **WHEN** une recette navigateur produit un rendu du candidat courant et CAB en vérifie le reçu
- **THEN** la page de prévisualisation sur l’hôte montre ce rendu et sa version
- **AND** un rendu périmé ou nettoyé cesse d’être servi

#### Scenario: Prévol refusé

- **WHEN** le prévol refuse l’admission
- **THEN** CAB affiche le motif et indique que le portail installé continue à servir sa version effective
