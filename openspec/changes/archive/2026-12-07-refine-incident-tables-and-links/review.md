# Revue documentaire du RUN Incidents

RUN `SCM-INCIDENTS-UI-20261207` · 7 décembre 2026.

## Périmètre et preuves

Les registres global et par projet partagent la coche accessible « Résolu »,
les colonnes dimensionnées à leur contenu et le résumé tronqué à trois lignes.
La fiche affiche le nom du projet comme lien et permet d’ouvrir la session de
codage associée au RUN lorsqu’elle existe.

Les trois contrôles suivants ont réussi sur la révision archivée du RUN.

| Contrôle | Reçu CAB |
| --- | --- |
| Chromium et Firefox, disposition et navigation des deux registres | `STAGE-1035-22-incidents-browser` |
| TypeScript | `STAGE-1035-22-incidents-types` |
| OpenSpec strict et intégration des exigences au canon | `STAGE-1035-22-incidents-openspec` |

Le rapport [STATISTICS.md](STATISTICS.md) a été généré par CAB sur la demande
`incidents-finish-statistics-20261207`. Les cinq tâches terminées figurent
dans [tasks.md](tasks.md).

## Livraison et activation

Le commit `09c5bd5c49afa15257ba0dcee4c3a7c3a2c4348b` contient les modifications
Incidents. La livraison CICDF `378` les a publiées sur Forgejo et GitHub dans
le RUN `SCM-GIT-FICHIERS-SESSION-20261207`. Le reçu CABU `AUTO-CABU-1036`
confirme l’installation de CAB `3.91.1`.

Le développeur a validé la clôture historique du RUN Incidents sur ces
preuves documentaires. Les reçus d’origine conservent leur rattachement au
RUN qui les a produits.
