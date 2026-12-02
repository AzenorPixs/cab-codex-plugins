## Aperçu et exécution

Réutiliser le dialogue ActionOverview et le contrôle administrateur de l’API
Actions. L’aperçu identifie le type, le code et les éléments observés. Son
empreinte lie l’identité PostgreSQL à l’état des fichiers du catalogue.
La confirmation est contrôlée sous le verrou du catalogue avant tout retrait.
Une divergence demande un nouvel aperçu. La projection Electric et
l’invalidation de la liste rendent le résultat visible après succès.

## Cohérence

La purge vise une action de statut Delete. Elle vérifie l’absence de document
actif ou d’entrée active réapparue. Les chemins de la corbeille sont dérivés
de l’identité validée par CAB. Le fichier Markdown et son annexe d’index
sont retirés avant la suppression de l’identité PostgreSQL. Une interruption
laisse cette identité accessible pour une nouvelle prévisualisation des
éléments restants. La purge préserve les composants communs et les cadrages
historiques des RUN.

Les rattachements Codex doivent être attestés par une provenance gérée par
CAB. Aucun rattachement n’est déduit d’un nom de fichier ou du code de l’action.

## Corpus TED

Retirer le document, son index et la branche spécifique de résolution et de
documentation dans les sources CAB. Les vérifications installées visent des
actions synthétiques.

## Intégrations des mandats et protection

Les mandats système CAB, CABD, CABU, CCAB et PROMPT ne sont ni désactivables ni
supprimables. Les contrôles côté serveur font foi quel que soit leur état
antérieur. CICD et CICDF ont chacun un plugin, son skill embarqué et une
commande dédiée dont le propriétaire est déclaré dans le corpus livré.

Le registre additif par action et compte conserve la provenance des
installations gérées, la dernière observation et les conflits. La
réconciliation utilise les commandes officielles du fournisseur sous
l’identité du compte déclaré, compare les empreintes des éléments gérés avant
retrait et vérifie le résultat après chaque effet. La désactivation conserve
le contenu livré nécessaire à la réactivation. Les mandats mis en corbeille
restent purgeables après vérification de l’absence de copies gérées. Les
profils Codex partageant le même compte sont dédupliqués par UID et aucun
rattachement n’est supposé pour un autre agent.

Le corpus associe explicitement ses composants aux mandats. Pour les autres
mandats, CAB dérive une identité stable du code et génère le plugin, le
skill et la commande à partir de la révision Markdown. La source régénérable
est conservée par le catalogue pendant l’inactivité. Les installations
générées passent par une marketplace locale isolée du compte.

## Conservation des contributions SGS

Le manifeste `historique/sgs.json` lie chaque chemin canonique d’archive au
SHA-256 de son rapport. CAB vérifie la copie au même nom sous `historique/`.
Quand l’original est présent, SGS garde son chemin dans le global et vérifie
son égalité avec la copie. Après retrait, SGS projette la copie avec le chemin
d’origine et la même empreinte. Le reçu CAB doit confirmer cette contribution
exactement une fois dans le manifeste global recalculé.

L’aperçu vérifie le global courant et l’égalité des rapports. Le retrait lie
ces faits au dossier de remplacement. Une déclaration ambiguë, une copie
altérée ou une origine non projetée empêche le retrait avec conservation.
