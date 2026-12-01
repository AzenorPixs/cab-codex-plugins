# Suppression de projet et harmonie des actions de configuration

Ce change remplace intégralement `delete-project-from-configuration`. La reprise couvre la purge CAB obligatoire, la suppression facultative du dossier, le récapitulatif et les protections du projet. Les tâches et preuves validées de la version 3.67.0 sont conservées. La recette du parcours Web est rouverte pour vérifier le delta d’interface.

Le correctif réutilise le style du bouton Modifier pour la corbeille située à gauche dans Configuration. Il précise les dimensions et l’absence de cadre apparent dans l’exigence existante du canon `system-platform`.

La [proposition](historique/2026-12-01-delete-project-from-configuration/proposal.md), la [conception](historique/2026-12-01-delete-project-from-configuration/design.md), les [tâches](historique/2026-12-01-delete-project-from-configuration/tasks.md), le [delta historique](historique/2026-12-01-delete-project-from-configuration/specs/system-platform/spec.md) et les [statistiques 3.67.0](historique/2026-12-01-delete-project-from-configuration/STATISTICS.md) sont repris à l’identique. Le RUN historique `DELETE-PROJECT-FROM-CONFIGURATION-20261201` et ses reçus restent les références de la première livraison. Le présent change ne synchronise que le delta visuel.

Le dossier remplacé est `openspec/changes/archive/2026-12-01-delete-project-from-configuration`. Son retrait suit l’archivage, la comparaison des cinq fichiers repris et le contrôle des références et statistiques.

Le rapport historique repris dans ce dossier est vérifié à l’identique. Son ancien emplacement reste requis par le catalogue SGS actuel pour la contribution au total du projet. Le retrait de l’archive précédente attend une reprise qui préserve aussi cette contribution et les références du RUN dans CAB.
