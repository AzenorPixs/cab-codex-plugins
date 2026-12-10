## ADDED Requirements

### Requirement: Poursuite du même RUN après un constat de livraison sans effet

Après un constat FAILED_NO_EFFECTS sur une livraison durable, CAB MUST
indiquer le passage où reprendre le RUN. CAB MUST distinguer un candidat
courant d’un candidat à requalifier et conserver les preuves antérieures.
La nouvelle tentative MUST être corrélée à la livraison interrompue.

#### Scenario: Version et candidat conservés

- **WHEN** la qualification reste valide et la version de reprise est identique
- **THEN** CAB peut admettre une tentative de Publication corrélée au même reçu et au même RUN

#### Scenario: Révision à qualifier

- **WHEN** une preuve de qualification est devenue obsolète
- **THEN** CAB indique le passage de Vérifications à reprendre, puis applique la progression normale du RUN

#### Scenario: Erreur du worker

- **WHEN** le worker s’arrête avec une erreur non résolue
- **THEN** CAB journalise la phase et le code d’erreur disponible, y compris le SQLSTATE lorsqu’il est connu
