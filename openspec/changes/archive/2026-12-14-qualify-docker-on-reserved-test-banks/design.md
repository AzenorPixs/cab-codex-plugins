## Admission

Une qualification Docker désigne un banc et comporte un scénario de test borné. Le service vérifie l’autorisation du RUN, le bail actif et sa génération avant dispatch. Le profil de banc fournit l’endpoint de test, son identité, la plateforme et le transport. Le processus du projet n’obtient aucun accès implicite à Docker par ses variables, ses arguments ou sa configuration utilisateur.

## Exécution

La branche Unix utilise un moteur identifié dans la configuration de banc. Le mode partagé explicite donne accès au socket depuis le service CAB, avec une recette bornée. La branche SSH réemploie le runner CAB authentifié et valide la cible. Le contexte provient de la révision du RUN, selon les règles de lecture et de transfert du banc. Le scénario peut définir les paramètres applicatifs et la sonde, avec les secrets résolus dans le périmètre d’exécution prévu. Les reçus ne consignent pas leurs valeurs.

## Cycle de vie

Les ressources temporaires appartiennent à une seule tentative. Le moteur constate le résultat de la construction, du démarrage et de la sonde puis vérifie la suppression des ressources créées. CAB restitue le bail sur preuve de nettoyage ou preuve d’absence d’effet. Si une perte de contact empêche la preuve, CAB conserve la protection et consulte le même reçu. Le bail CAB sérialise l’accès par ressource. Un verrou sur le chemin canonique du socket empêche les accès mutateurs concurrents de CAB, y compris via deux noms ou transports, en incluant la construction et la publication d’images. La qualification garde une intention locale protégée jusqu’à la preuve de restitution. Les clients extérieurs à CAB ne participent pas à cette réservation.
