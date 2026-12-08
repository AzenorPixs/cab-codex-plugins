# Comptage des paquets distincts entre forges — code non attribué

## Why

L’Overview compte actuellement deux fois un paquet envoyé sur deux forges.
Le développeur demande un total par nom et version du paquet.

## What Changes

- Dédupliquer le total et le minimum vérifié toutes forges confondues.
- Conserver les preuves d’identité par dépôt.
- Afficher « Paquets publiés distincts » dans l’Overview.
