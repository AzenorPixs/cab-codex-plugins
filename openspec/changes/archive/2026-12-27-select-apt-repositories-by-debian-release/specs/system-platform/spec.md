## ADDED Requirements

### Requirement: Dépôts APT adaptés à la Debian de l’hôte

CAB MUST sélectionner les définitions de dépôts Debian, MongoDB Community, Proxmox VE, Tailscale, Debian Multimedia, PostgreSQL PGDG, Microsoft Packages, GitLab CE et EE, GitLab Runner et MariaDB Community d’après le nom de code de l’hôte Debian. Les profils initiaux sont Debian 13 Trixie et Debian 14 Forky. Les suites proposées MUST correspondre à une publication attestée du fournisseur pour la version et le dépôt concernés.

#### Scenario: Consulter les dépôts sur Debian 13 Trixie

- **WHEN** CAB tourne sur Debian 13 Trixie
- **THEN** le tableau présente les quatre suites Debian Trixie, Proxmox VE, Tailscale, Debian Multimedia, PostgreSQL PGDG, Microsoft Packages, GitLab CE, GitLab EE, GitLab Runner et MariaDB Community 11.8 pour Trixie
- **AND** MongoDB Community 9.0 est proposé sur amd64, architecture dont l’index publie le serveur
- **AND** les suites des autres versions Debian des familles concernées et Webmin Sarge sont masqués

#### Scenario: Consulter les dépôts sur Debian 14 Forky

- **WHEN** CAB tourne sur Debian 14 Forky
- **THEN** le tableau présente les quatre suites Debian Forky, Tailscale, Debian Multimedia, PostgreSQL PGDG et GitLab Runner pour Forky
- **AND** aucun préréglage MongoDB Community, Proxmox VE, Microsoft Packages, GitLab CE, GitLab EE ou MariaDB Community 11.8 sur Forky n’est proposé avant qu’une publication adaptée soit attestée
- **AND** les anciennes entrées Trixie ou Bookworm des familles concernées sont masquées même si elles figurent dans les sources locales ou un relevé persistant

#### Scenario: Préserver les sources et opérations APT

- **WHEN** la sélection visible est calculée ou recalculée
- **THEN** CAB conserve les fichiers APT, les identifiants des sources locales et les références de provenance des paquets gérés
- **AND** les autres familles de dépôts restent visibles selon leur relevé
- **AND** une activation suit le parcours existant avec trousseau dédié et index signé

#### Scenario: Consulter les dépôts complémentaires indépendants du nom de code Debian

- **WHEN** CAB affiche le catalogue des dépôts
- **THEN** Kubernetes 1.38 est proposé sur sa suite plate et Caddy sur sa suite any-version et Claude Code sur le canal officiel stable
- **AND** ces entrées sont présentées sur Trixie et Forky

#### Scenario: Consulter les branches NodeSource maintenues

- **WHEN** CAB tourne sur Debian 13 Trixie ou une version supérieure sur amd64 ou arm64
- **THEN** le catalogue propose les branches NodeSource maintenues 22.x, 24.x et 26.x via nodistro
- **AND** CAB reprend l’identifiant d’une source locale correspondant déjà à la branche proposée
- **AND** les branches non maintenues et les préversions ne sont pas proposées comme définitions par défaut
