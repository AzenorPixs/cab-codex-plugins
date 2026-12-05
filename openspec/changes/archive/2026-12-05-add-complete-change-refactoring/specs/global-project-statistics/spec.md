## ADDED Requirements

### Requirement: Statistiques de la reprise complète d’un change
Après une remise à zéro acceptée, SGS MUST retirer l’ancienne contribution active et recalculer le rapport global. À la clôture du RUN de reprise, le nouveau rapport MUST utiliser uniquement les mesures et preuves de ce RUN et conserver la traçabilité historique dans le service.

#### Scenario: Réouverture sous RCF ou RCFP
- **WHEN** CAB a supprimé le rapport de l’ancien cycle
- **THEN** SGS ne réintroduit pas ses données dans le global
- **AND** la clôture réintègre la nouvelle contribution sans doublon
