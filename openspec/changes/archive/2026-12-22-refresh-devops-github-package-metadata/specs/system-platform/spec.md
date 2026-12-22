## ADDED Requirements

### Requirement: Actualisation manuelle d’un paquet Github

CAB MUST permettre à un administrateur de demander l’actualisation des métadonnées d’un paquet depuis la colonne Actions. CAB MUST employer une icône et un libellé accessible distincts de Mettre à jour.

#### Scenario: Vérifier un seul paquet

- **WHEN** un administrateur choisit Actualiser pour un paquet
- **THEN** CAB MUST relire son état local et rechercher sur Github la dernière version disponible compatible avec son canal et son artefact, dès que les opérations de ce paquet le permettent et indépendamment du délai de collecte automatique
- **AND** CAB MUST afficher l’attente et le résultat de la vérification, regrouper les demandes concurrentes du même paquet et conserver les dernières métadonnées valides si une source échoue
- **AND** CAB MUST exécuter l’actualisation sans télécharger ni installer l’artefact

#### Scenario: Ouvrir les détails et le dépôt

- **WHEN** l’utilisateur active le nom d’un logiciel dans le tableau
- **THEN** CAB MUST ouvrir l’overview de son installation
- **AND** le nom de dépôt sous celui du logiciel MUST ouvrir le dépôt Github correspondant
