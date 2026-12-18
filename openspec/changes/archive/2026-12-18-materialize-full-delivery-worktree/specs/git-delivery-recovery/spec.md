## ADDED Requirements

### Requirement: Matérialisation du candidat de publication intégrale

Pour toute nouvelle publication CICDF ou GITF, CAB MUST créer un worktree de publication dédié au reçu et y matérialiser l’arbre issu de la capture intégrale admissible. CAB MUST attester le commit de base, l’arbre et la provenance des entrées capturées. La dispense de worktree de codage reste applicable.

#### Scenario: Capture de toutes les sources admissibles

- **WHEN** CAB prépare une nouvelle publication intégrale
- **THEN** CAB MUST intégrer les ajouts, modifications et suppressions admissibles de la copie de travail, de l’index commun et des index de session couverts par le mandat, quelle que soit leur origine
- **AND** CAB MUST vérifier la concordance du worktree et de son index avec les entrées Git de l’arbre attesté en préservant les copies et index sources pendant la préparation.

#### Scenario: Divergence des entrées

- **WHEN** les sources présentent plusieurs états d’un chemin admissible
- **THEN** CAB MUST appliquer les règles de rapprochement et de protection du candidat avant fusion
- **AND** CAB MUST suspendre la fusion et exposer la provenance des entrées lorsqu’une divergence reste à résoudre.

#### Scenario: Modification tardive des sources

- **WHEN** une source est modifiée après la capture
- **THEN** CAB MUST préserver la modification dans sa source et vérifier les protections d’actualisation avant fusion
- **AND** CAB MUST obtenir une nouvelle qualification avant d’inclure une modification de l’arbre attesté.
