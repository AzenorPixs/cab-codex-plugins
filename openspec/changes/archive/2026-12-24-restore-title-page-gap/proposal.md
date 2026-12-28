## Motivation

Le réglage `titles.page_gap` active le sélecteur d'espacement, mais le rendu
ne produit pas sa propriété CSS. La recette comparative des catalogues a
reproduit le défaut sur les deux révisions testées.

## Périmètre

Rendre au réglage d'espace au-dessus du titre son effet sur les composants
déjà ciblés. Interpoler les valeurs aux deux bornes et traiter zéro comme
une valeur explicite. Conserver la persistance, la pagination et le rendu
hérité lorsque le réglage est absent.
