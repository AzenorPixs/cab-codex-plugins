# Conception

Le prévol du retrait lie le worktree, la base Git, le remplacement et le
dossier source exact. Les fichiers de la source doivent correspondre à
la base et aux octets de la copie principale. Le retrait du worktree
produit une liste de suppressions obligatoires dans l’index de la session.

La projection sur la copie principale attend la vérification des forges.
CAB vérifie le commit, synchronise les fichiers publiés et réconcilie SGS.
Une réconciliation en attente garde son reçu et bloque la Clôture.

Les tâches numérotées conservent leur identifiant. Une tâche non numérotée
emploie une référence dérivée du SHA-256 du document, de la ligne physique
et de son libellé. Les copies historiques originales restent inchangées.
