## Motivation

Le formulaire d’ajout occupe le bas du catalogue APT. L’action doit être accessible dans la barre du catalogue et regrouper la saisie, la vérification des dépôts et l’ajout dans un Overview.

## Évolution

- Placer **Ajouter un paquet APT** immédiatement à gauche d’**Actualiser** sur la page du catalogue APT.
- Déplacer le formulaire et les étapes de vérification et de confirmation dans l’Overview.
- Réutiliser la vérification des index et l’enregistrement du catalogue, avec les droits d’administration existants.

## Impact

La barre d’actions partagée accueille un bouton facultatif utilisé par le catalogue APT. Le cycle OpenSpec modifie l’exigence existante du catalogue APT, issue de `manage-apt-packages-and-repositories-from-devops`. Aucun changement d’API ni migration.
