## Why

Une copie locale de Docker Compose ou de Dive doit être administrable dans CAB à partir de sa provenance réelle.

## What Changes

- Exposer la mise à jour et la désinstallation des copies locales reconnues.
- Reprendre les binaires autonomes aux chemins vérifiés et utiliser APT pour Dive installé par paquet.
- Afficher Docker Compose puis Drivers Nvidia en dernières lignes de l’inventaire Docker.

## Impact

Les moteurs GitHub et Docker ainsi que la capacité `system-platform` sont concernés.
