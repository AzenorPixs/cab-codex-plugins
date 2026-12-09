## archive-index — code non attribué

- [x] 1. Valider le delta OpenSpec sur la garde d’archivage.
- [x] 2. Contrôler l’index du RUN dans l’évaluation et la confirmation. Afficher le diagnostic.
- [x] 3. Qualifier les états admissibles, le refus sur index ouvert et la concurrence sur un projet de recette.

### Preuves de qualification

Le reçu `STAGE-1088-11-archive-index-guard` couvre le contrôle de syntaxe
TypeScript et PostgreSQL dans l’atelier sur le worktree qualifié par TED.
Les cas couvrent la présence d’un index OPEN, les états RELEASED et
RETIRED, l’absence d’index, un index étranger, la concurrence sur un
index et sur sa création ainsi que la conservation d’un reçu existant.
Le projet de recette dispose de sa propre base PostgreSQL isolée.
