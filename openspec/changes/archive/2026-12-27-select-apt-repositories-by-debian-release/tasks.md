## 1. Catalogue

- [x] 1.1 Sélectionner les dépôts prédéfinis d’après l’identité Debian de l’hôte et filtrer les anciennes suites dans le tableau.

- [x] 1.2 Ajouter NodeSource 22.x, 24.x et 26.x pour Debian 13 et ultérieures.

- [x] 1.3 Ajouter MariaDB Community 11.8 pour Trixie et le canal officiel stable de Claude Code.

## 2. Vérifications

- [x] 2.1 Qualifier Trixie et Forky, les anciennes observations et les sources locales. Vérifier OpenSpec et le runtime APT en TED.

- [x] 2.2 Vérifier les branches NodeSource, leurs index signés et le dossier final.

Reçus CAB : OpenSpec strict et 18 tests APT sur PostgreSQL isolé, tentative 15 du RUN. Les 14 index tiers Trixie et Forky ont passé le contrôle APT signé avec leurs clés dédiées dans un atelier temporaire. Le témoin TED atteste le runtime actif et le schéma conservé, puis le report des sources.

Revue finale, tentative 21 : OpenSpec strict et 19 tests APT réussis. Les index NodeSource 22.x, 24.x et 26.x, MariaDB Community 11.8 et Claude Code stable ont été vérifiés avec les clés officielles dans l’atelier. Les trois exécutables Node.js ont démarré sur Trixie amd64 sans installation système. Le runtime final a été attesté, puis reporté.
