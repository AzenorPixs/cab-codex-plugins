## MODIFIED Requirements

### Requirement: Atelier temporaire des sessions pilotées

CAB MUST attribuer un atelier par RUN sous /tmp/cab à toute exécution de
test directe ou pilotée. CAB MUST réutiliser exclusivement une identité
d’atelier vérifiée et conserver les reçus durables hors de /tmp et la
protection des anciens effets incertains. Une migration autorisée d’un
ancien atelier MUST préserver les identités et les ateliers des pairs.

#### Scenario: Premier essai piloté

- **WHEN** le codeur demande son premier essai autorisé
- **THEN** CAB crée l’atelier isolé du RUN sous /tmp/cab

#### Scenario: Atelier disparu

- **WHEN** /tmp a été nettoyé alors qu’une opération reste incertaine
- **THEN** CAB conserve l’intention et les preuves, sans rejeu

#### Scenario: Ancien atelier dans les sources

- **WHEN** un ancien RUN possède un atelier dans les sources
- **THEN** CAB MUST refuser les nouvelles écritures de test dans cet atelier et conserver les preuves et les protections du RUN
