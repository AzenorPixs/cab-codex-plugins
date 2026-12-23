## Installation

Le paquet vérifie la provenance du fichier de migration actif et l’inscription dans Django. Lorsqu’un fichier TED inédit demeure hors du manifeste du paquet, CAB le retire de l’inventaire public uniquement lorsque son empreinte et le reste du paquet concordent. Les octets sont conservés à côté du point de restauration avec une intention idempotente. Une migration supplémentaire du paquet doit suivre une opération distincte.

## Reprise

Le même RUN réintègre les octets de migration attestés dans le candidat. Le contrôleur vérifie leur présence dans Django en lecture seule et ne réapplique pas le DDL. Les données de la migration restent présentes. Le nouveau candidat utilise un point distinct et le point initial reste conservé. Un ancien effet incertain ou un schéma divergent bloque la reprise.
