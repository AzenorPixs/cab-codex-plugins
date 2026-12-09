# Préservation lors de la réécriture

Le moteur CAB lit les trailers du message d’origine et du message soumis à l’aide de Git. Si la valeur effective d’OpenSpec-Change disparaît ou change, l’édition est refusée avant la création d’un objet ou le déplacement d’une référence. Le client indique que la valeur doit être conservée.

Les tests isolés reproduisent la perte, vérifient le refus et vérifient la conservation du trailer lors d’une édition valide. L’association elle-même reste régie par les règles de création et de lecture de l’historique.
