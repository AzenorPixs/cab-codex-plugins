## Décision

Le moteur compare les entrées Git du candidat CICDF avant tout commit. Une concordance déjà incluse dans l’index qualifié réutilise la preuve existante. Une fusion ajoutant du contenu au candidat produit une proposition et exige une qualification de la révision résultante.

Le diagnostic lie la tentative, la base, la tête, l’index et les entrées de fichier. Il ne contient pas de contenu brut. Le parcours de reprise peut obtenir un aperçu ciblé des différences et qualifier les seules écritures autorisées. Le LLM reprend les actions disponibles et présente le diff exact si une décision reste nécessaire. Si les préimages changent, l’aperçu est recalculé.

Le périmètre reprend les exigences pertinentes de `add-resilient-run-recovery-and-isolate-git-worktrees` pour la reprise du RUN, de `enable-concurrent-project-deliveries` pour le candidat intégral et de `refresh-reconciled-changelog-plan` pour la reprise du journal. Les archives sont conservées.
