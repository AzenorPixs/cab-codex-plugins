## ADDED Requirements

### Requirement: Reprise d’un bail navigateur local de passage

CAB MUST permettre la restitution d’un bail navigateur local si les reçus du même passage, l’arrêt de l’exécuteur isolé et le nettoyage de l’atelier sont vérifiés. CAB MUST lier son reçu à l’identité du bail et refuser une preuve devenue périmée.

#### Scenario: Reprendre une restitution locale

- **WHEN** la dernière utilisation du navigateur est attestée et son atelier est propre
- **THEN** CAB restitue le bail du passage et conserve le reçu de reprise pour la même demande

#### Scenario: Protéger un usage non réconcilié

- **WHEN** une opération est active ou indéterminée, ou une identité observée diverge
- **THEN** CAB conserve le bail et les reçus existants
