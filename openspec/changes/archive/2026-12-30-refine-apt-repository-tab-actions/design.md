## Contexte

La création de dépôts et l’inscription des paquets proviennent de l’archive `2026-12-22-manage-apt-packages-and-repositories-from-devops`. L’en-tête partagé provient de la présentation des catalogues et du change `2026-12-23-manage-devops-package-updates`. Ces archives conservent leurs exigences, preuves et historiques.

## Décisions

- Ajouter un emplacement optionnel avant Actualiser dans l’en-tête partagé. Seul APT l’utilise, dans l’onglet Dépôts.
- Réutiliser la sélection qui ouvre le dialogue existant. Conserver la condition administrateur et la désactivation pendant une opération en cours.
- Rendre le formulaire d’ajout de paquet dans le panneau Paquets.

## Validation

Vérifier l’ordre des actions, le dialogue sans soumission, le formulaire selon l’onglet et les droits en Chromium et Firefox. Contrôler le delta OpenSpec, le build et la génération servie par TED.
