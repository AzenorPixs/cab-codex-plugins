## Why

L’alignement guidé de CAB 4.22.0 appelle randomUUID à l’ouverture et lors
d’un nouveau parcours. La fonction est indisponible sur une origine HTTP
non locale, où le parcours échoue avant une demande d’alignement.

## What Changes

Réutiliser le générateur d’identifiants CAB pour les deux actions. Ajouter
une recette Chromium servie sur une origine HTTP non locale. Le change
guide-and-recover-branch-alignment reste archivé avec ses preuves de
retrait et de restauration.
