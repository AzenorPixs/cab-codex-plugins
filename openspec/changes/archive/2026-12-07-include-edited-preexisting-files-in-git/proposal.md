# Inclure les fichiers retouchés dans la publication GIT

Code non attribué.

## Why

Un RUN GIT a modifié deux fichiers dont le dossier de travail contenait déjà un correctif antérieur. L’index isolé contenait les deux fichiers complets et la publication a été suspendue parce que le protocole n’explicitait pas que le mandat autorise leur contenu final.

## What Changes

- Attribuer au RUN GIT chaque fichier effectivement modifié dans son périmètre, indépendamment de ses modifications ou de son indexation précédentes.
- Comparer les contenus avant et après l’écriture et conserver l’empreinte des entrées concernées de l’index commun.
- Protéger les chemins intacts, les réservations étrangères, les effets incertains, les conflits et le mode NV.
- Harmoniser le mandat distribué, le noyau CAB et la documentation. Le moteur applique cette règle à partir du mandat du RUN.

## Impact

- Capacité `system-platform`, réservation, indexation et publication du change.
- La livraison CICDF et l’installation CABU de ce correctif suivent leurs propres reçus.
