# Qualification de la typographie des binaires

L’opération CAB `2344` du RUN `SCM-ADMINISTRATION-APPEARANCE-20261212-01` a rendu deux tableaux
reproduisant le balisage des onglets Actifs et Inactifs, avec la
feuille de styles de la génération réellement servie. Chromium a
confirmé la largeur effective de chaque fenêtre de rendu. Les tailles
de référence observées sont de 20 px pour les en-têtes et les valeurs,
et de 19 px pour les chemins.

| Largeur CSS | Hauteur Actifs | Hauteur Inactifs |
| --- | --- | --- |
| 390 px | 220 px | 220 px |
| 768 px | 220 px | 220 px |
| 1366 px | 47,5 px | 47,5 px |
| 1920 px | 47,5 px | 47,5 px |

Le retour avant échelle et les hauteurs sont communs aux deux
onglets. Ce contrôle reprend les deux tâches du change d’origine.
