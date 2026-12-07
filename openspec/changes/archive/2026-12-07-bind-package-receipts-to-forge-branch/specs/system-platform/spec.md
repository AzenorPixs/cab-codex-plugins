## MODIFIED Requirements

### Requirement: Réutilisation des reçus vérifiés de publication de paquets

CAB MUST rapprocher des inventaires les reçus de paquets dont le nom, la
version et l’empreinte sont vérifiés. Il MUST dédupliquer l’union pour chaque
cible, paquet et version. L’observation MUST exposer le minimum vérifié et
les identités historiques qui restent sans cible corroborée. Un total dont
la couverture est incomplète MUST rester inconnu.

#### Scenario: Inventaire courant et preuve d’une publication retirée
- **GIVEN** deux preuves de la même publication et un reçu vérifié d’une ancienne publication encore rattachée à la cible
- **WHEN** CAB projette les publications du projet
- **THEN** la première publication ne compte qu’une fois et l’ancienne conserve sa place dans l’historique.

#### Scenario: Cible historique non rattachée
- **GIVEN** un reçu historique vérifié dont la cible ne peut être corroborée ni rapprochée d’une identité observée
- **WHEN** CAB calcule les compteurs
- **THEN** il expose la preuve séparément et conserve le total exhaustif inconnu.

#### Scenario: Dépôt cible avec une branche déclarée
- **GIVEN** une branche de forge déclarée dans `project.env` et un reçu vérifié dont la signature couvre cette branche
- **WHEN** CAB observe le projet à partir du fichier source
- **THEN** la branche participe à la vérification de la signature et le reçu corroboré entre dans le minimum vérifié.
