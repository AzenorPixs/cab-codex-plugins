## Pourquoi

Le catalogue DevOps doit permettre de suivre les outils Docker et NVIDIA déjà utilisés dans l’environnement Debian.

## Quoi

- Inscrire six paquets APT Docker, avec `uidmap` lié à `docker-ce`, et le toolkit issu du dépôt NVIDIA Container Toolkit.
- Inscrire Dive et Docker Compose dans le catalogue GitHub.
- Préserver les fiches configurées et les reçus existants pendant l’initialisation.

## Capacités modifiées

- `system-platform` : entrées initiales des catalogues APT et GitHub.

## Impact

Les écritures concernent les métadonnées des catalogues. Les opérations système restent soumises à leurs confirmations existantes.
