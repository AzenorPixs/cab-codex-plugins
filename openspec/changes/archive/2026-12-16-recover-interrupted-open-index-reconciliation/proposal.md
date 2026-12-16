# Réconcilier une reprise interrompue de l’index ouvert

## Why

Une interruption après modification de Git peut laisser le RUN sur l’ancienne base et le reçu en `UNKNOWN`. Le moteur doit constater les mutations déjà réalisées et terminer la seule mise à jour des métadonnées.

## What Changes

Ajouter une reprise administrative sur aperçu puis confirmation avec empreinte. Vérifier les références, le worktree et les deux index. Conserver la sauvegarde et la preuve originale. Corriger l’import du modèle RUN dans le chemin normal. La qualification de la nouvelle base demeure nécessaire.
