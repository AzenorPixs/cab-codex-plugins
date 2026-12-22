## Reprise du retrait de publication

La publication enregistre l'intention de reprise dans le reçu qui a constaté le différé. Cette intention identifie la branche, le chemin du worktree, la cible et le commit. Les nouveaux reçus sont les seuls inscrits au rattrapage automatique.

CAB réessaie la projection sous le verrou Git quand le seul différé résultait de réservations concurrentes. Une projection divergente ou un effet indéterminé reste protégé. Le retrait attend la clôture du RUN et contrôle la provenance, l'intégration et l'usage de la copie. Le moteur réutilise la preuve des préimages du reçu et l'identité Git du worktree. Le reçu garde la cause initiale du différé et son résultat de reprise.

La reprise est idempotente. Une copie physiquement retirée laisse uniquement la suppression conditionnelle de sa référence à effectuer si Git et le disque concordent. Les contenus locaux étrangers aux preuves ne peuvent être écrasés par la reprise. Le traitement périodique du service reprend les intentions enregistrées après un redémarrage.
