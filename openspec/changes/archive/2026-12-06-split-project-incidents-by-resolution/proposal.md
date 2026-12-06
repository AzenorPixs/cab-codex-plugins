# Répartir les incidents du projet entre deux onglets

Code non attribué.

## Why

Le registre paginé mêle les incidents en cours et les déclarations résolues, ce qui gêne le suivi des incidents à traiter.

## What Changes

- Afficher les onglets « En cours » et « Résolus » sur la page Incidents de chaque projet.
- Appliquer le classement avant la recherche et la pagination, avec actualisation lors d’un changement d’état.
- Conserver la consultation de tous les états pour les appels API sans filtre.
