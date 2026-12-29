## ADDED Requirements

### Requirement: Protection de la clôture d’une recette TED privée

CAB MUST contrôler que le profil de recette privée ne peut ni publier, ni agir sur le déploiement actif, y compris après une tentative de changement de mandat. La décision d’archivage MUST vérifier le sceau de recette et l’empreinte du rapport du RUN.

#### Scenario: Une autre session utilise le portail

- **GIVEN** un autre RUN réserve le déploiement actif
- **WHEN** la recette privée a qualifié ses contrôles et restitue son atelier
- **THEN** CAB MUST permettre la clôture et l’archivage de cette recette sur ses preuves propres

#### Scenario: Une ressource ou un effet demeure protégé

- **WHEN** une opération de la recette reste incertaine ou l’atelier ne peut être rendu de façon vérifiable
- **THEN** CAB MUST conserver ses protections et refuser la clôture réussie
