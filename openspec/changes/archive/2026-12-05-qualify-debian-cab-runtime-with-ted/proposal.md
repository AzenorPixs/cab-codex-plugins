# Qualifier le runtime Python du paquet CAB avec TED

## Why

Le RUN de réservation par étape a reçu `ted-version-invalid` malgré la
concordance des versions 3.85.0. Son manifeste JSON a été lu comme un
marqueur texte. Les modules du paquet appartiennent à root et requièrent
un parcours distinct de l’édition des fichiers ordinaires.

## What Changes

- Reconnaître la racine et le manifeste officiels du paquet CAB.
- Préparer une copie privée et contrôlée du runtime Python sur l’hôte,
  puis qualifier et reporter les fichiers cadrés par le RUN.
- Préserver les profils TED existants et l’installation APT par CABU.
- Vérifier après activation le parcours du RUN précédent avec le paquet
  réellement installé.

## Capabilities

### Modified Capabilities

- `coding-session-autonomy` — admission, intégrité, essai et clôture TED du paquet.

## Impact

Les archives du catalogue TED, de l’alignement de version, des ateliers
et des réservations par tentative restent les preuves de leurs périmètres.
Le correctif réutilise leurs contrats et ne retire aucune archive.
