# Conception

La règle est placée dans SCM et référencée, sans nouveau moteur ni registre.
Les preuves sont conservées dans les supports et reçus déjà prévus : critère,
entrées pertinentes, environnement, commande, résultat et référence durable.
Un changement d’entrée directe ou transitive, de dépendance, de configuration,
d’environnement, une preuve périmée ou un doute invalident la partie concernée.

La revue globale finale demeure une étape explicite de couverture et
d’intégration. Elle peut réutiliser un contrôle encore admissible, mais doit
exécuter les vérifications manquantes. Le protocole CAB décide toujours si un
reçu est admissible pour la révision courante ; aucun digest n’est réécrit.

Les tests doivent produire leurs reçus nécessaires dès leur exécution, sans
second script qui réaffirme seulement les mêmes succès. La publication et
l’activation gardent leurs preuves propres, distinctes des tests source.
Les commandes à effets incertains ne sont jamais rejouées pour obtenir un log.
