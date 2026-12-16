## Cycle du RUN

Le reçu de Publication associe la cible locale, la base, le commit préparé,
l’archive et le périmètre. Avant tout effet externe, CAB matérialise et vérifie
l’intégration locale sous ses réservations Git. Le passage Nettoyage dispose
d’une preuve durable de cette intégration. Il vérifie l’identité de la
copie, la révision de sa branche, l’absence d’utilisateurs et les fichiers
locaux, y compris les fichiers ignorés. Il retire le dossier et vérifie la
disparition du rattachement Git avant de supprimer la branche locale sous garde
de révision. La reprise Publication utilise le même reçu et le commit figé.

Si le travail doit être conservé, le reçu indique l’élément et le motif. Une
opération indéterminée garde ses protections. La reprise vérifie les effets
déjà accomplis avant d’entreprendre les suivants.

## Alignement manuel

L’API relève les références locales et leurs rattachements CAB. Une action
manuelle autorisée qualifie les candidats, applique les intégrations autorisées
avec preuves, retire les worktrees éligibles et constate le nouvel inventaire.
Les opérations et leurs messages sont affichés par étape dans le même aperçu.
Le décompte inclut la branche principale et exclut les références distantes.
Sa lecture planifiée est indépendante de l’alignement. Une erreur de lecture
conserve le dernier nombre vérifié ou signale son indisponibilité.
