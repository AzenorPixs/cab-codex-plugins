# GIT01 — Alignement des commits et publications Git des prompts de codage

## Objectif

Préciser dans les sept prompts de codage le commit global de l'état non ignoré
du projet, puis la publication du même SHA vers les dépôts configurés, dans
l'ordre local, Forgejo, GitHub et GitLab. Le prompt n'inspecte pas le contenu
des changements avant de les inclure.

## Motivation

Une session a créé un commit couvrant 259 fichiers, puis s'est arrêtée sur une
divergence GitHub, laissant GitLab en attente. Le processus doit publier l'état
complet demandé et traiter une divergence par une mise à jour distante protégée
par le SHA effectivement observé.

## Portée

- Appliquer la règle aux SCM, ISM, CISM, SCMP, ISMP, CISMP et ACSP.
- Publier le même SHA après chaque étape réussie, dans l'ordre local, Forgejo,
  GitHub, GitLab.
- Employer `--force-with-lease` lié au SHA observé seulement lorsque la branche
  distante contient un historique absent du dépôt local. Cette opération
  remplace l'historique divergent de la branche ciblée.
- Porter les sept prompts en version 0.2 ; les marqueurs 0.1 existants sont
  incrémentés et un marqueur est ajouté à ISM et ISMP, qui n'en avaient pas.
- Maintenir l'agnosticité des prompts : aucune commande ou dépendance propre à
  un outil de gestion de projets n'est ajoutée.

## Hors périmètre

- Toute modification d’un outil externe ou appel à ses commandes de synchronisation.
- Toute fusion ou rebase automatique de l'historique distant.
- Toute publication vers une autre branche, un autre dépôt ou un autre
  fournisseur que ceux définis dans le projet cible.
- Toute modification des comportements Git hors de la clôture des prompts de
  codage concernés.
