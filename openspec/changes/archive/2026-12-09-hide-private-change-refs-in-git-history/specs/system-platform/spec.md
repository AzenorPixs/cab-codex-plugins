## ADDED Requirements

### Requirement: Visibilité des branches privées dans l’historique Git
CAB MUST masquer les branches privées locales `refs/heads/cab/change/*` dans les décorations de la liste des commits et conserver les autres décorations.

#### Scenario: Afficher un commit portant une branche privée CAB
- **WHEN** un commit apparaît avec une branche privée locale CAB, un tag, une branche ordinaire et un trailer `OpenSpec-Change`
- **THEN** l’historique masque la branche privée et affiche les autres décorations applicables
- **AND** CAB affiche le sujet suivi de ` | ` puis de l’identifiant du change et permet la recherche par cet identifiant
- **AND** la consultation laisse les références Git intactes.
