# Configurer l’écoute réseau de CAB

Code non attribué.

## Why

Le service CAB est actuellement lié à la boucle locale. Il doit être utilisable
sur le réseau dès l’installation, avec une écoute ajustable par l’administrateur.

## What Changes

- Écouter par défaut sur toutes les interfaces disponibles en TCP sur le port 8790.
- Ajouter les paramètres d’écoute à Administration → Serveur Web, dans Réseau.
- Conserver les réglages dans `/etc/cab/cab.json` et les appliquer au redémarrage.
- Autoriser l’accès direct par l’adresse IP locale réellement jointe et préserver
  les contrôles d’hôte, l’authentification, la protection CSRF et le socket Unix.

## Impact

- Capacité OpenSpec `system-platform`, démarrage du service, configuration
  d’administration et documentation d’exploitation.
