## ADDED Requirements

### Requirement: Alignement manuel des branches depuis l’aperçu Git

Le bloc Git MUST afficher le nombre de branches locales, branche principale
comprise, à côté du nom de la branche principale configurée. L’aperçu des
branches MUST offrir l’action « Alignement des branches » aux utilisateurs
autorisés à exécuter cette action sur le projet.

#### Scenario: Parcours manuel

- **WHEN** un utilisateur autorisé déclenche l’alignement
- **THEN** CAB MUST inventorier, qualifier, intégrer si autorisé, retirer les espaces éligibles et vérifier le résultat
- **AND** l’aperçu MUST afficher pour chaque étape un succès, un avertissement ou un échec avec les motifs et effets constatés.

#### Scenario: Branche conservée

- **WHEN** une branche reste occupée, protégée, hors mandat ou insuffisamment qualifiée
- **THEN** CAB MUST la préserver et afficher le motif dans l’aperçu.

#### Scenario: Recalcul du compteur

- **WHEN** Git est sollicité pour le projet ou que survient le recalcul quotidien à une heure tirée au sort
- **THEN** CAB MUST recalculer le nombre de branches locales à partir du dépôt en lecture seule
- **AND** cette lecture MUST préserver les références, les branches et les worktrees.
