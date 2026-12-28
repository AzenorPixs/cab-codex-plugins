## 1. Instances et administration PostgreSQL

- [x] 1.1 Présenter les blocs et la navigation Instances, avec l’en-tête Projets, les états noir et blanc et les lignes Instance, Serveur, Port.
- [x] 1.2 Enregistrer les métadonnées des clusters. Qualifier l’allocation, les conflits, la vérification après bascule et la restauration.
- [x] 1.3 Présenter les bases, chemins, tailles, droits directs et hérités et édition des rôles.
- [x] 1.4 Documenter les deux pages et la portée des opérations.

## 2. Validation finale

- [x] 2.1 Valider OpenSpec, le build Web, la recette navigateur et les scénarios PostgreSQL sur banc isolé.
- [x] 2.2 Vérifier le portail actif via TED, examiner la révision qualifiée et reporter cette révision.

## Preuves

- Validation stricte du change, vérification TypeScript et construction Vite.
- 7 tests d’instances et 25 tests APT sur PostgreSQL isolé. Requêtes de chemins et de tailles, renommage et révocation exercés sur deux bases de recette. Les contrôles de ports occupés et de repli utilisent des doubles hôte.
- Chromium et Firefox à 390 et 1 440 px sur le bundle qualifié et une API de recette.
- Portail et schéma attestés par TED, génération Web `43ed14ab79eb7e5303334a8011254c1b88ed3bd4d52a81e3a50d6f2a78258cc1`. Revue et report sous `SCM-DEVOPS-DATABASE-INSTANCES-20261229`. Le cluster actif CAB et le conteneur PostgreSQL ont conservé leurs ports.
