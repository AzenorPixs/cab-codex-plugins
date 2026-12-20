# Conception

L’action TED `amend_preflight` est réservée à l’autorité du RUN. Elle accepte l’empreinte courante, un identifiant de demande stable, les fichiers à ajouter et le choix du profil avec état. Elle utilise le verrou du RUN et les réservations de la cible. CAB vérifie le prévol initial, la version du paquet, le consommateur et les préimages avant de qualifier un candidat distinct.

Le nouveau reçu est enregistré dans la même transaction que le prévol courant. Les refus gardent l’ancien candidat et le précédent reçu. Le parcours refuse un prévol avec des éditions, une preuve qualifiée, un effet en cours ou une préparation de bascule. Les fichiers d’un nouveau candidat restent dans l’atelier. L’amendement ne modifie pas le déploiement actif.
