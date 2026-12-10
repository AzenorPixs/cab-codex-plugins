# Sélection du Dockerfile dans les constructions CAB

## Motivation

OpenIAM fournit `Dockerfile` à la racine. Le constructeur CAB impose actuellement `dockerfile` dans le contrôle des sources et dans la commande Docker.

## Modification

Accepter les deux noms dans le constructeur de la Fabrique et de la CI/CD. Conserver la priorité du nom historique et signaler dans la Fabrique l'absence des deux noms avant tout lancement de Docker.

## Impact

Le changement concerne le constructeur et le diagnostic de la Fabrique. Il ne demande aucune migration ni modification de la configuration des projets.
