## Preuves et effet

L’aperçu identifie le RUN, son reçu terminal, ses réservations, son index
privé, son instantané et les fichiers à rapprocher. Le contrôle distingue
le contenu local préservé et les octets déjà publiés dans l’historique.
Une archive déplacée reste vérifiable sous le chemin exact de l’archive
du change.

Sous verrou, le même aperçu doit rester valide avant le passage de
l’index à RELEASED. Le journal local, l’index commun, les refs privées
et l’instantané restent intacts. L’archivage du RUN conserve son effet
propre. La recette utilise des archives, chemins et reçus indépendants
de l’index qui a signalé le défaut.
