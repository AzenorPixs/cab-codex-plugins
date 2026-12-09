## Décisions

Le socle de l’index isolé porte le diff qualifié. CAB vérifie sa relation
avec la tête de publication et l’absence de modifications communes aux
chemins métier. Le journal est contrôlé sur les octets du commit courant.
L’index commun accepte une entrée égale au résultat qualifié ou à la
tête pour le seul worktree vérifié. Le verrou de commit revérifie la tête
et l’index. Le commit hérite de la version courante sous NV et laisse
les tags inchangés.

Le report TED déjà attesté reste éligible lorsque la publication conserve
le contenu qualifié et que la version installée correspond au projet.
