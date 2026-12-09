## MODIFIED Requirements

### Requirement: Concordance Git à la reprise de Publication

CAB MUST vérifier les différences d’index au regard du résultat à publier. Toute divergence qui pourrait écraser un changement concurrent MUST rester protégée.

#### Scenario: Entrée Git identique
- **WHEN** l’index commun a évolué mais contient la même entrée que la révision qualifiée
- **THEN** CAB MUST admettre cette concordance et conserver les autres entrées.

#### Scenario: Avancée compatible sur un worktree qualifié

- **WHEN** la tête cible descend de la base du worktree vérifié et que l’index commun correspond à cette tête ou au contenu qualifié
- **THEN** CAB MUST accepter la concordance et publier le diff Git sous NV si les chemins métier du diff sont identiques entre la base et la tête
- **AND** CAB MUST contrôler l’Action Changelog sur l’historique de la tête et conserver la version courante et les tags.

#### Scenario: Avancée divergente

- **WHEN** la branche n’est plus descendante, un chemin métier a changé ou l’index commun porte une autre entrée
- **THEN** CAB MUST conserver le RUN, son index et ses preuves, et refuser le commit sur la base divergente.
