## Motivation

La standardisation des titres a conservé l'alignement des catalogues APT,
Github et Flatpak dans la recette comparative sur HVP1. La recette archivée
des titres ne couvre toutefois aucune de ces trois routes.

## Périmètre

Ajouter une commande de test frontend pour contrôler les trois routes React
avec des réponses locales déterministes dans Chromium et Firefox. Mesurer
le contenu sous le titre à 390 et 1 440 px et vérifier les onglets APT au
clavier. Un second build permet de contrôler le delta entre deux révisions.

Le test couvre l'exigence existante du catalogue des moteurs de paquets,
sans changement de comportement. Les archives de référence conservent leurs
preuves historiques.
