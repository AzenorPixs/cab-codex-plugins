## ADDED Requirements

### Requirement: Reprise documentaire d’une sonde TED clôturée sur preuve native

CAB SHALL permettre au propriétaire natif d’une sonde TED clôturée et complétée de constituer et d’archiver son dossier OpenSpec en vérifiant les preuves du même RUN.

#### Scenario: Contrôles de provenance et d’absence d’effets

- **GIVEN** la clôture native et le reçu de complétion d’une sonde concordent avec le refus attendu
- **WHEN** le propriétaire applique l’aperçu de reprise documentaire
- **THEN** CAB vérifie les preuves et les protections courantes, écrit les résultats des tâches et le rapport, et journalise l’archive dans le RUN d’origine
- **AND** CAB ne relance aucun prévol et conserve ses reçus d’origine

#### Scenario: Reprise documentaire concurrente

- **WHEN** une demande est répétée ou interrompue après l’écriture de l’archive
- **THEN** CAB retrouve le dossier concordant et le même reçu, et refuse un dossier divergent ou un effet non résolu
