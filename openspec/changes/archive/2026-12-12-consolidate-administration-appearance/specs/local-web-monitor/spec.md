## MODIFIED Requirements

### Requirement: Compteurs de binaires dans Administration

Les totaux des binaires actifs et inactifs MUST être mis à jour via Electric à partir du registre. La projection MUST être limitée aux totaux et accessible aux administrateurs.

#### Scenario: Un binaire devient inactif
- **WHEN** le registre passe un binaire d’actif à inactif
- **THEN** les deux compteurs sont actualisés dans la page ouverte

### Requirement: Consultation des binaires actifs et inactifs

Les liens du bloc Binaires MUST ouvrir /administration/binaries et, pour les compteurs, l’onglet correspondant. Les tableaux MUST se mettre à jour via Electric et rester accessibles aux seuls administrateurs.

#### Scenario: Consultation des processus arrêtés
- **WHEN** un administrateur sélectionne le compteur Inactifs
- **THEN** le tableau de l’onglet Inactifs affiche les processus arrêtés du registre
