# Conception

Les passages principaux attestés et leurs événements historiques fournissent le décompte et le dernier libellé. Une réussite exige un passage terminé avec ses deux bornes. Une fermeture administrative historique seule fournit un libellé de Clôture. Les étapes non requises sont tracées par le cycle et exclues de ce compteur de réalisation. Les profils historiques gardent leur dénominateur.

La table PostgreSQL `sessions` conserve un résumé par RUN. La projection des sessions expose le même décompte et le dernier libellé à la lecture initiale et dans Electric. Les opérations existantes de validation et d’archivage alimentent cette projection. Un verrou sur la session sérialise les mises à jour de RUN partageant le même identifiant natif.

La première création de l’archive de session peut enregistrer l’épingle du propriétaire avec la projection personnelle existante. Une reprise de reçu conserve le choix de désépinglage du propriétaire. La migration reprend en une fois les données vérifiables des archives et préserve les autres épingles.
