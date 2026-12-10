## ADDED Requirements

### Requirement: Mandat CAB de base des nouveaux RUN

Le service MUST inclure CAB une seule fois dans le cadrage initial de tout nouveau
RUN direct ou piloté. Le service MUST fixer la révision, le contenu et l’empreinte
du mandat CAB avant toute opération du RUN. Les mandats complémentaires MUST
conserver leurs contrôles d’autorisation, leur portée et leurs priorités.
L’admission MUST refuser l’absence d’une révision active utilisable de CAB.

#### Scenario: Ouvrir un RUN sous NV

- **WHEN** la demande d’ouverture fournit NV seul
- **THEN** le RUN fixe CAB et NV avec leurs révisions et conserve la version selon NV

#### Scenario: Répéter une ouverture

- **WHEN** la même demande d’ouverture est réémise pour le même RUN
- **THEN** le service restitue le RUN et ses révisions initiales, même après une révision du catalogue

#### Scenario: Reprendre un RUN historique

- **WHEN** un RUN antérieur reprend avec son cadrage enregistré
- **THEN** la reprise conserve le cadrage et les révisions enregistrés
- **AND** un ajout de CAB exige un amendement autorisé et traçable
