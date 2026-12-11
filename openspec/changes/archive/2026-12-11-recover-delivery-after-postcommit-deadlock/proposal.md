# Reprendre une livraison interrompue après commit

## Why

Une livraison peut rester dans l’état UNKNOWN après un interblocage PostgreSQL alors que le commit, le tag et l’alignement de version sont terminés et qu’aucune étape aval n’a été émise.

## What Changes

Ajouter une reprise administrative sur preuves. Elle rapproche l’interruption, les reçus, les références et l’absence de dispatch avant de poursuivre le même reçu sur son commit d’origine.
