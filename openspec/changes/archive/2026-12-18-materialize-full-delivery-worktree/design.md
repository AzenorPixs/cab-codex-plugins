# Conception

## Capture et matérialisation

CAB fige l’arbre intégral admis ainsi que sa base et sa provenance. La préparation du worktree à partir de cet arbre ne sollicite ni l’index partagé ni les fichiers courants pour obtenir son contenu. Les ajouts, suppressions, modes et entrées Git du worktree concordent avec l’arbre attesté. Les réservations d’effets et les règles de résolution d’index existantes s’appliquent.

## Ordre des passages

1. Au premier Nettoyage, CAB vérifie les ressources de développement et de recette selon le cycle courant.
2. En Publication, CAB matérialise puis vérifie le candidat intégral et atteste son intégration locale sur la branche cible. Le reçu désigne le commit retenu et les seules ressources de publication à retirer.
3. Au retour au Nettoyage, CAB vérifie l’identité, l’occupation et le contenu du worktree avant de retirer son dossier, son enregistrement et ses références temporaires. CAB vérifie chaque retrait et conserve la preuve d’intégration.
4. CAB reprend la Publication depuis le commit attesté sur le même reçu. GITF publie les références Git. CICDF construit et publie les artefacts attendus à partir de ce commit.

## Reprise

Avant tout effet externe, un retrait incomplet ou incertain maintient la protection et expose le motif. CAB relit le reçu et les preuves courantes pour poursuivre seulement les effets restants. Une nouvelle qualification est requise si une divergence affecte le contenu à publier. Les RUN historiques gardent le parcours correspondant à leur reçu enregistré.
