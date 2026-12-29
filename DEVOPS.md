# DEVOPS.md
Version : 0.9

<!-- cab-devops-reference: full 28909d5c4062353a79ad2e99a67b017666c5f001ef0e12af16dfba4504c17505 9362a4605576fc818d64972cd72d2795d198d169717ce8c121e46619e5f05af8 -->
Relevé de projet généré par CAB.
Début du relevé (UTC) : 2026-12-28T20:47:06.613809+00:00
Environnement d’exécution CAB : Machine physique

## Configuration locale — project.env

  * Le fichier project.env à la racine du projet est protégé par les sections 9 et 10 d’AGENTS.md.
  * Pour un travail autorisé, seul un processus local extrait les affectations littérales utiles et vérifiées comme non secrètes.
  * Exemples : PROJECT_*, LOCAL_DEFAULT_BRANCH, GIT_* et REMOTE_*.
  * La lecture brute, l’exécution et le chargement du fichier par un agent sont interdits. Les agents ne créent, ne modifient et ne régénèrent pas ce fichier.
  * Les références aux accès SSH et PostgreSQL décrivent les outils locaux. Les secrets ne sont ni restitués, ni affichés, ni journalisés.
  * Chemin absolu des outils de développement : /home/devops
  * Chemin absolu des projets : /home/devops/datas
  * Compte POSIX : devops
  * Groupe POSIX : labdev

## Périmètre du relevé

  * Les sondes système concernent l’hôte CAB. Les rubriques Docker et LXC identifient leurs bancs respectifs.
  * Les outils sont interrogés avec les binaires indiqués.
  * Python : le manifeste déclare les dépendances et les outils de compilation. Les versions et chemins d’installation sont observés dans les venv du projet.
  * JavaScript : la version déclarée, la version verrouillée par npm et la version observée dans les installations locales sont affichées séparément.
  * Le relevé décrit les observations. La qualification fonctionnelle dépend des tests du projet.

# Système d'exploitation

  * Debian GNU/Linux 13 (trixie)
  * hvp1.pixs.fr

# Matériels

## TPM

  * Chemin : /dev/tpmrm0
  * Version : 2.0
  * Fabricant : INTC
  * Identifiant fournisseur : 0x494E5443
  * Révision de spécification : 1.38
  * Registres PCR : sha1: [] ; sha256: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23] ; sha384: [] ; sm3_256: []
  * Accès TPM : OK

# Logiciels

## Conteneur Docker

  * Docker version 29.10.2, build 57d3ebd
  * /usr/bin/docker
  * /var/run/docker.sock
  * debian:stable-slim
  * Accès TPM : OK
  * Les agents de codage et les agents orchestrateurs sont autorisés à préparer, exécuter, répéter et nettoyer les tests du projet dans ce conteneur, y compris avec les droits root, sans demander d’approbation supplémentaire. Cette autorisation couvre le conteneur et les ressources dédiées aux tests.

## Conteneur LXC

  * Les variables LXC sont chargées depuis project.env. Résultat du banc commun déclaré.
  * LXC_IP LXC_USER LXC_PASSWORD
  * Environnement Debian non vérifié
  * Accès TPM : Indisponible (accès SSH au LXC)
  * Les agents de codage et les agents orchestrateurs sont autorisés à préparer, exécuter, répéter et nettoyer les tests du projet dans ce conteneur, y compris avec les droits root, sans demander d’approbation supplémentaire. Cette autorisation couvre le conteneur et les ressources dédiées aux tests.
  * Binaires et bibliothèques installés pour les tests ne sont pas à désinstaller après tests.

## Docker-Compose

  * Docker Compose version v5.8.1
  * /usr/local/bin/docker-compose

## Git

  * git version 2.47.3
  * /usr/bin/git

## OpenSSH & SSHPASS

  * OpenSSH_10.0p2 Debian-7+deb13u4, OpenSSL 3.5.10 1 Dec 2026
  * /usr/bin/ssh
  * sshpass 1.10
  * /usr/bin/sshpass

## OpenSSL

  * OpenSSL 3.5.10 1 Dec 2026 (Library: OpenSSL 3.5.10 1 Dec 2026)
  * /usr/bin/openssl

## PostgreSQL Client

  * psql (PostgreSQL) 17.12 (Debian 17.12-0+deb13u1)
  * /usr/bin/psql

## PostgreSQL Serveur

  * Non vérifiable
  * 127.0.0.1:5432
  * Les variables PostgreSQL sont chargées depuis project.env.
  * PG_HOST PG_PORT PG_DATABASE PG_USERNAME PG_PASSWORD

# Langages

## Go

  * go version go1.27.5 linux/amd64
  * /home/devops/go/current/bin/go

## Node

  * v24.24.0
  * /home/devops/node/current/bin/node

## NPM

  * 11.21.3
  * /home/devops/node/current/bin/npm

### Dépendances JavaScript du projet

  * Inventaire incomplet : limite d'entrées de découverte atteinte


## Python

  * Python 3.14.11
  * /home/devops/python/current/bin/python3
  * venv : disponible

### Gestionnaire de paquets

  * pip 26.3 from /home/devops/python/current/lib/python3.14/site-packages/pip (python 3.14)
  * /home/devops/python/current/bin/pip3

### Dépendances du projet

  * Django ==6.1.3 : 6.1.3 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * django-ninja ==1.7.1 : 1.7.1 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * uvicorn ==0.54.0 : 0.54.0 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * mcp ==2.3.0 : 2.3.0 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * httpx ==0.28.1 : 0.28.1 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * psycopg [binary]==3.3.6 : 3.3.6 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * asgiref ==3.12.1 : 3.12.1 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * sqlparse ==0.6.0 : 0.6.0 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * argon2-cffi ==25.1.0 : 25.1.0 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages
  * cryptography ==50.0.2 : 50.0.2 --> /home/devops/datas/cab/.cab-tests/DCAB/venv/bin/python3
    * Environnement : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Installation : /home/devops/datas/cab/.cab-tests/DCAB/venv/lib/python3.14/site-packages

### Outils de compilation

  * Cython : non installé
    * Environnement vérifié : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Déclaration : Cython ==3.5.0
    * Source : pyproject.toml — [build-system].requires
  * Nuitka : non installé
    * Environnement vérifié : /home/devops/datas/cab/.cab-tests/DCAB/venv
    * Déclaration : Nuitka ==4.3.1
    * Source : pyproject.toml — [build-system].requires

# Outils de spécification

## OpenSpec

  * 2.3.0
  * /home/devops/.local/npm/bin/openspec

## SpecKit

  * indisponible (binaire absent)
  * /home/devops/.local/bin/specify

# Prompts

  * Dossier des prompts : /var/lib/cab/prompts
  * Index des prompts : /var/lib/cab/prompts/INDEX.md

# Tests navigateurs extérieurs en mode headless

La détection relève la version et le chemin des navigateurs.

## Chromium

  * Chromium 156.0.8078.159 built on Debian GNU/Linux 13 (trixie)
  * /usr/bin/chromium
  * Mode headless : --headless

## Firefox

  * Mozilla Firefox 153.9.0esr
  * /usr/bin/firefox
  * Mode headless : --headless
<!-- cab-devops-end -->
