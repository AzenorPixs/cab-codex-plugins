# Comptage des publications de paquets sur reçus vérifiés — code non attribué

## Why

Le calcul du compteur utilise déjà les reçus pour établir l’existence d’une
publication. Il doit aussi réutiliser leurs identités vérifiées, notamment
quand un paquet publié a disparu de l’inventaire courant.

## What Changes

- Unir les reçus vérifiés et les inventaires par cible, paquet et version.
- Exposer le minimum rattaché à un dépôt identifié et les preuves historiques
  en attente de rattachement. Conserver un total inconnu si la couverture
  ne permet pas de trancher.
