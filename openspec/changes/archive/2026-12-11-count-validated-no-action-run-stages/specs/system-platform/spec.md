## MODIFIED Requirements

### Requirement: Progression réelle dans les tableaux Sessions

Dans les vues globale et par projet, les onglets Ouvertes, Archivées et Épinglées MUST présenter dans la colonne Étape le nombre d’étapes validées et le dénominateur sur la première ligne, puis la dernière étape jouée sur la deuxième. CAB MUST fournir les mêmes données dans la lecture initiale et via Electric. Un décompte historique impossible à établir MUST apparaître comme non renseigné.

#### Scenario: Lecture et actualisation du compteur

- **WHEN** CAB enregistre la première validation d’une étape distincte
- **THEN** la première ligne est actualisée via Electric sans rechargement et la deuxième ligne indique la dernière étape jouée.

#### Scenario: Recalcul d’une étape dispensée dans un RUN clôturé

- **GIVEN** un RUN clôturé dont une étape dispensée a été validée sur preuve native
- **WHEN** CAB recalcule la projection historique
- **THEN** le passage validé est crédité dans Sessions et via Electric
- **AND** les états, reçus de clôture et épingles personnelles existantes sont conservés.
