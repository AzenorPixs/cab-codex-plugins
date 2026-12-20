# Répartir les réglages POSIX des projets

## Why

Les quatre réglages ajoutés sous Administration → Projets sont regroupés
dans la colonne de droite. Le développeur a validé leur répartition sur
les deux colonnes et le retrait des deux textes redondants.

## What Changes

- Placer le mode des dossiers et le mode des fichiers non exécutables
  sous les deux chemins.
- Placer le mode des fichiers exécutables et les extensions sous le
  compte et le groupe.
- Supprimer les textes accolés aux chemins. Conserver l’empilement sur
  écran étroit et le défaut 2770 pour les dossiers.

Le delta reprend la disposition de l’archive
`maintain-project-root-posix-permissions`. Les archives existantes conservent
la provenance des réglages et de leur projection.
