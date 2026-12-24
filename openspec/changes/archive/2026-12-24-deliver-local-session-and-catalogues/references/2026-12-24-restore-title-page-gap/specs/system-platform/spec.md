## MODIFIED Requirements

### Requirement: Réglages de disposition et de navigation

Blocs MUST régler largeur minimale, espacement, nombre maximal par ligne et
empilement. Colonnes MUST régler largeur et espacement latéraux, marges et
empilement. Titres MUST régler taille, graisse, couleur et espacements.
Top barre et Menus MUST régler dimensions, typographie, espacements, couleurs
et indicateurs visuels. Le bandeau MUST proposer un mode de défilement
et les menus MUST distinguer navigation latérale et onglets horizontaux.

#### Scenario: Application d’un réglage de disposition

- **WHEN** l’administrateur règle la largeur latérale ou l’espace d’un titre
- **THEN** les composants concernés appliquent la valeur avec l’échelle responsive de la page.

#### Scenario: Régler l’espace au-dessus du titre

- **WHEN** un réglage d’espace au-dessus du titre est défini pour les pages concernées
- **THEN** le titre concerné MUST appliquer la valeur effective, y compris zéro
- **AND** CAB MUST interpoler l’espace entre deux profils qui définissent une valeur
- **AND** en l’absence de personnalisation, le titre MUST reprendre sa présentation de référence.
