# Adapter le catalogue des dépôts APT à la Debian de l’hôte

## Why

Le catalogue CAB propose des définitions figées et peut présenter une suite d’une autre version Debian. L’hôte doit déterminer la sélection visible, y compris lorsque son dernier relevé ou ses fichiers locaux contiennent des suites anciennes.

## What Changes

- Sélectionner les suites Debian, MongoDB Community, Proxmox VE, Tailscale, Debian Multimedia et PostgreSQL PGDG selon le nom de code Debian de l’hôte.
- Proposer aussi Microsoft Packages, GitLab CE et EE, GitLab Runner, Kubernetes, Caddy, MariaDB Community, Claude Code et les branches NodeSource maintenues selon leurs suites attestées.
- Prévoir Trixie et les dépôts attestés pour Forky. Retirer Webmin Sarge du catalogue affiché.
- Préserver les sources APT locales, la provenance des paquets et le parcours de validation des index signés.

La demande complète l’administration des dépôts de l’archive manage-apt-packages-and-repositories-from-devops et la restitution de refine-devops-package-table-status. Les règles d’édition et les reçus de edit-devops-package-metadata-and-home restent applicables.
