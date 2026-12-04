## MODIFIED Requirements

### Requirement: Atelier prioritaire pour les tests

Le cadrage SHALL définir les capacités et réservations des bancs autorisés.
CAB MUST limiter les écritures de test à l’atelier du RUN sous /tmp et
exposer les sources et la cible TED en lecture seule. Les prompts et
mandats MUST appliquer ce contrat commun.

#### Scenario: Recette exigeant un privilège absent de l’atelier

- **WHEN** le cadrage autonome couvre une ressource disponible et qualifiée
- **THEN** le codeur peut l’utiliser dans le périmètre autorisé sans arbitrage supplémentaire
- **AND** CAB vérifie la voie technique et la réservation du banc. Le protocole historique de justification LXC/Docker reste applicable aux autres RUN

#### Scenario: Navigateur ou outil générant un profil

- **WHEN** un test autorisé doit créer un profil, un cache, une capture, un journal ou un autre fichier
- **THEN** CAB MUST diriger les écritures vers l’atelier, y compris si l’environnement parent indique un répertoire temporaire différent

#### Scenario: Test TED sur les fichiers modifiés

- **WHEN** TED qualifie des fichiers modifiés sur l’hôte
- **THEN** CAB MUST exécuter le test depuis l’atelier et exposer les fichiers déployés réels en lecture seule, avec le même contrôle d’empreinte et de report

#### Scenario: Isolation indisponible

- **WHEN** une commande ou un banc demande un accès en écriture hors de l’atelier de test
- **THEN** CAB MUST refuser l’exécution avant cet effet
