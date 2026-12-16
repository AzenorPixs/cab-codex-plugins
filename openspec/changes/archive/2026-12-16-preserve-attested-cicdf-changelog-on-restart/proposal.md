# Préserver le changelog attesté lors d’une reprise CICDF

## Why

Une réparation de l’index et une réconciliation sans effet peuvent concerner
deux tentatives distinctes. La réouverture doit conserver la preuve du
changelog de la tentative réconciliée. Un index conservé peut aussi avoir
perdu son RUN créateur.

## What Changes

Revalider le dossier de réconciliation et le journal avant de le réutiliser.
Ne demander une preuve d’attribution d’archive qu’au chemin concerné et
signaler explicitement une provenance insuffisante.
