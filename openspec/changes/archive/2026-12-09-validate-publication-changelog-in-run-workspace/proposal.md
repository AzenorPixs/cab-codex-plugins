# Contrôler le Changelog dans le répertoire du RUN

## Motif

En publication, CAB lit le Changelog dans le worktree isolé, puis confronte l’index de session au dépôt principal. Un journal correctement indexé dans le worktree est alors refusé.

## Évolution

Réserver et modifier le journal pendant l’Action Changelog de l’étape 11. Vérifier ses octets et son index dans le même répertoire de travail, pour un RUN direct sur le projet comme pour un RUN isolé en worktree.

Un journal correctement publié peut aussi rester en retard dans les sources
si le report global du worktree rencontre une modification locale. L’Action
doit couvrir chaque change de sources quel que soit le profil de travail.

Le correctif rend le report du journal indépendant du report global,
sur preuve d’un contenu publié et d’un état local antérieur attesté.
La rédaction demeure à la charge de l’agent ou du développeur à l’étape 11.
