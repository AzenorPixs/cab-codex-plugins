## Why

Une mise à jour CAB peut réinstaller une base de paquet plus ancienne que plusieurs reports TED successifs. Une avance Git indépendante peut aussi modifier un fichier reporté entre les deux qualifications.

## What Changes

- Reconnaître la chaîne vérifiée de reports d’un même RUN.
- Admettre une source fusionnée par CAB uniquement si ses préimages et la base du paquet actif sont prouvées.
- Préserver les refus de divergence, les contrôles de concurrence et les preuves de migration.

## Impact

Réouverture d’un report TED avec état avant publication. Le correctif complète le change archivé `requalify-reported-ted-before-publication` et le traitement `CCAB-NV-SAME-VERSION-20261222`.
