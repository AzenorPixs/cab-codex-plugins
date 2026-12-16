# Conception

Un fichier importé doit conserver l’empreinte et le mode de la préimage observée lors de la création du worktree. Cette préimage doit appartenir au parent de la livraison précédente vérifiée et le fichier publié doit rester identique dans le commit courant. La simulation de retrait vérifie tous les autres chemins et le worker répète les contrôles avant d’aligner la copie isolée.

La reprise exige la closure locale précédente, la preuve de retrait retenu, le tag et la version attestés et l’absence de reprise aval. Elle réutilise le reçu et les contrôles des références distantes.
