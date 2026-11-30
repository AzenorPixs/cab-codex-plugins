## ADDED Requirements

### Requirement: Typographie adaptative du Résumé des étapes du cycle

Le détail de session MUST appliquer les tailles de police de référence suivantes dans « Étapes du cycle → Résumé » et ses commandes de navigation. Les tailles sont exprimées en pixels CSS pour une échelle générale de 100 %.

L’échelle générale de police MUST rester applicable. Au-delà du Full HD, la présentation existante MUST rester applicable.

#### Scenario: Consulter le Résumé aux quatre largeurs de référence

- **WHEN** le sous-onglet Résumé est affiché à l’une des quatre largeurs de référence
- **THEN** les polices calculées correspondent à la grille et à l’échelle générale de police
- **AND** les deux tableaux conservent toutes leurs lignes et leur défilement horizontal lorsqu’il est nécessaire

| Élément | Full HD 1 920 | HD 1 366 | Tablette 768 | Mobile 390 |
| --- | ---: | ---: | ---: | ---: |
| Onglet parent Étapes du cycle | 17 | 16 | 16 | 15 |
| Sous-onglets Résumé et étapes numérotées | 15 | 14 | 14 | 13 |
| Titres des trois sections | 19 | 18 | 18 | 17 |
| Total des cycles, durée, rôles, tokens et coûts | 16 | 15 | 14 | 14 |
| Numéro et intitulé de chaque étape | 16 | 15 | 15 | 14 |
| Métriques de chaque étape | 14 | 13 | 13 | 12 |
| Texte d’aide | 15 | 14 | 14 | 13 |
| En-têtes et cellules des deux tableaux | 12 | 12 | 12 | 12 |

#### Scenario: Consulter une étape ou utiliser une largeur supérieure au Full HD

- **WHEN** le développeur consulte un panneau d’étape numéroté ou ouvre le Résumé au-delà de 1 920 pixels CSS
- **THEN** les contenus de ces panneaux conservent leur typographie habituelle
