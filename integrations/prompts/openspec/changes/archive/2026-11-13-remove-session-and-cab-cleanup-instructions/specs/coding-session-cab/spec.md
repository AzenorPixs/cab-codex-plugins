## ADDED Requirements

### Requirement: Absence de consignes de nettoyage des sessions et données CAB

Les sept prompts de codage MUST NOT demander, autoriser, vérifier ou relancer
le nettoyage ou l’effacement des sessions natives Codex/OpenCode ou de données
gérées par CAB.

#### Scenario: Fin d’une session de codage
- **WHEN** un prompt de codage atteint sa fin normale après les validations et rapports requis
- **THEN** il applique la clôture normale du RUN prévue par CAB sans demander le nettoyage ou l’effacement de la session native ou de données gérées par CAB

### Requirement: Conservation des procédures ciblées hors périmètre

La suppression des consignes visées MUST préserver le rattachement, la
coordination, les statistiques et la clôture normale requis par CAB, ainsi que
les procédures conditionnelles de suppression des rapports BLOCKER.md et
BLOCKERS.md.

#### Scenario: Suppression des rapports de blocage
- **WHEN** un prompt de codage traite un rapport BLOCKER.md ou BLOCKERS.md devenu obsolète après archivage
- **THEN** il conserve la procédure conditionnelle existante de suppression de ce rapport

#### Scenario: Nettoyage d’artefacts de tests
- **WHEN** une validation génère des artefacts temporaires propres aux tests, sans lien avec une session native ou des données CAB
- **THEN** les règles applicables de nettoyage de ces artefacts restent en vigueur
