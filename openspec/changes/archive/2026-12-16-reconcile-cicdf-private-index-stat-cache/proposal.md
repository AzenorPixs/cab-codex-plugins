# Rapprocher le cache de stat de l’index privé CICDF

## Why

Une livraison arrêtée avant effet peut conserver deux empreintes brutes de
l’index privé après un contrôle de changelog. Synscope a observé cet écart sur
le reçu n° 2, avec son arbre et son index partagé intacts.

## What Changes

Reproduire l’admission historique avec son empreinte brute et vérifier
indépendamment le plan durable sur l’index actuel. Contrôler sa référence
de conservation et rendre la vérification du changelog sans rafraîchissement.
Maintenir les contrôles de références, de qualification et d’absence d’effet.
