## Why

CAB utilise un seul compte PostgreSQL pour son service, les migrations, les sauvegardes et Electric. Le nom de ce compte doit converger de `cab_app` vers `cab` dès l’installation initiale et lors d’une mise à niveau.

## What Changes

- Créer et afficher le compte `cab` au premier démarrage.
- Renommer en place le rôle `cab_app` sur les installations existantes, en conservant ses droits et l’identité de ses objets.
- Préserver les données, la publication, le slot et les abonnements Electric.
- Qualifier la reprise après interruption, le refus d’une collision de nom et la conversion des installations encore à rôles distincts.
