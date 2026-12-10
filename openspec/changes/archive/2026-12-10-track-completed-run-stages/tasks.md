## Décompte et persistance

- [x] 1.1 Calculer le décompte d’étapes distinctes à partir des passages attestés et persister par RUN dans la session de codage.
- [x] 1.2 Reprendre les archives et épingler les RUN incomplets dans le compte de leur propriétaire.

## Diffusion et qualification

- [x] 2.1 Alimenter l’API et Electric et afficher le compteur et la dernière étape sur deux lignes dans les tableaux Sessions.
- [x] 2.2 Vérifier les tentatives répétées, la reprise des archives, l’isolation des épingles et l’actualisation de la colonne.
- [x] 2.3 Vérifier le contrat OpenSpec, mettre à jour les documents et préparer l’archivage.

## Preuves de qualification

Le reçu CAB 2187 confirme sur PostgreSQL la reprise du cas historique, le décompte unique des tentatives, les écritures indépendantes pour deux RUN d’une même session, la conservation des épingles personnelles et le retour de migration. La même recette contrôle le contrat du flux Electric et réussit les contrôles TypeScript, Vite et OpenSpec strict.

PROJECT.md, TECHNICAL.md, BUILD.md et README.md documentent les comportements et la migration. Les supports de suivi portent le change sans attribution de code. DEVOPS.md et les règles de travail restent applicables aux mêmes outils.
