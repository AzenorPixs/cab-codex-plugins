## 1. Contrat et réconciliation

- [x] 1.1 Définir les déclencheurs, l’unicité et les motifs de report dans OpenSpec.
- [x] 1.2 Raccorder le recalcul à la création et à la déclaration des projets READY.
- [x] 1.3 Réutiliser l’observation, l’écriture conditionnelle, le journal et la projection.

## 2. Contrôles et documentation

- [x] 2.1 Qualifier l’initialisation, l’idempotence, les refus et les reprises.
- [x] 2.2 Vérifier la régression de la progression et la cohérence du protocole.

### Sous-lots

- `initialize-project-state-from-evidence-SL01`, code non attribué. Contrat et recalcul, tâches 1.1 à 1.3.
- `initialize-project-state-from-evidence-SL02`, code non attribué. Contrôles et documentation, tâches 2.1 et 2.2. Dépend du premier sous-lot.

### Preuves de qualification

Le RUN SCM-PROJECT-STATE-INITIALIZATION-20261211 enregistre les dix
régressions Python et la compilation des quatre modules dans le reçu
STAGE-1126-10-project-state-initialization. Le reçu
STAGE-1126-10-project-state-openspec confirme la validation stricte du delta.
Les essais contrôlent le fichier fictif et la projection Django en SQLite.
La convergence de l’instance active reste à vérifier après CABU.
