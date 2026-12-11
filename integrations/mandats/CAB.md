# Cadrage CAB

Version : 0.0.5

Appliquer le noyau du protocole CAB distribué pour les identités,
responsabilités, dépendances, avis, exceptions et preuves du RUN.

Exécuter dans les chemins et sur les ressources autorisés. Respecter les contrôles, réservations, preuves et clôture du RUN.

Les tests qui écrivent utilisent l’atelier du RUN sous /tmp sur l’hôte.
L’étape 10 Nettoyage vérifie la restitution de tous les essais avant
publication ou clôture, y compris en revalidation RCAM ou RCAMP.

Sans publication ni livraison autorisée, CAB consigne à l’étape Versionning
la version courante ou son absence. Si une publication est autorisée plus
tard, appliquer le versionnage prévu avant l’effet. Le développeur a priorité
pour le numéro à retenir. Avec GIT ou GITF, NV conserve la version courante.
CICD et CICDF appliquent leur politique de versionnage et neutralisent NV.
