# Actualiser l’état des incidents CAB avec Electric — code non attribué

## Why

Le tableau des incidents peut afficher un état périmé pendant quinze secondes
lorsqu’un autre acteur prend en charge ou résout une déclaration.

## What Changes

- Utiliser un flux Electric filtré par projet pour signaler les états d’incident.
- Actualiser la page courante sur ce signal et conserver le rafraîchissement
  périodique lorsqu’il est indisponible.

## Impact

- Tableau des incidents, proxy Electric et configuration de son accès PostgreSQL.
