## Reprise

Le moteur de fusion existant valide chaque résolution sur un chemin dont la
réservation expirée est attestée. Le reçu contient l’identifiant du blob Git,
le digest de l’aperçu et l’identité de la frontière. Il conserve les
empreintes des écritures avant l’aperçu.

Lors de l’admission et du redémarrage, la preuve est recalculée. La source
et l’index du RUN restent inchangés jusqu’au travail du passage habituel.
Un blob absent, une résolution hors du chemin expiré ou une préimage
divergente maintiennent la protection. La fusion effective utilise la
commande Git de réconciliation contrôlée.
