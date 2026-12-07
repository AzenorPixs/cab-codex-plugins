# Progression du jalon d’un projet sur preuves CAB — code non attribué

## Why

Le projet doit avancer automatiquement quand ses faits prouvent un jalon
supérieur. Un changement du nombre de changes ouverts peut coexister avec
un jalon déjà acquis. Le développeur garde la maîtrise de la déclaration.

## What Changes

- Projeter en PostgreSQL les compteurs observés et leurs preuves.
- Calculer les jalons déterministes avec une garde non régressive et une
  comparaison du fichier source à la révision relue.
- Adapter DOP, DOPP et EDP à cette politique et conserver l’arbitrage LLM
  pour la maturité documentaire.
