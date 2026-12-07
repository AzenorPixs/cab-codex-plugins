## ADDED Requirements

### Requirement: Distribution des prompts du parcours du projet

CAB MUST rendre IDP, SIP/SIPP, CSP/CSPP et DIC/DICP disponibles dans les
catalogues neufs et installés. Il MUST mettre à jour les révisions distribuées
d’origine reconnues de DOP/DOPP, EDP et GSCM/GSCMP, en préservant les
personnalisations, les suppressions locales et les autres entrées.

#### Scenario: Réconciliation d’un catalogue installé
- **GIVEN** un catalogue existant avec une révision d’origine de DOP et un DOPP personnalisé
- **WHEN** le nouveau paquet réconcilie le catalogue
- **THEN** les nouveaux codes libres apparaissent, DOP est actualisé et le DOPP personnalisé reste identique.
