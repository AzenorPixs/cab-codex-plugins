## ADDED Requirements

### Requirement: Présentation des contributions des archives retirées dans le global
Le rapport global MUST supprimer la rubrique autonome d’une ancienne archive après son retrait. Si une contribution est reprise, le rapport MUST la présenter sous le change d’accueil en identifiant le chemin d’origine et son empreinte.

#### Scenario: Une contribution reprise reste consultable après retrait
- **WHEN** une archive est retirée et sa contribution vérifiée est hébergée par un change de remplacement
- **THEN** le rapport global affiche une seule fois les mesures d’origine sous le change d’accueil
- **AND** l’ancien chemin est présenté comme provenance historique sans rubrique de change autonome
