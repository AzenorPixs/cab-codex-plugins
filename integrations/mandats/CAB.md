# Cadrage CAB

Version : 0.0.6

Appliquer le noyau du protocole CAB distribué pour les identités,
responsabilités, dépendances, avis, exceptions et preuves du RUN.

Exécuter dans les chemins et sur les ressources autorisés. Respecter les contrôles, réservations, preuves et clôture du RUN.

Pour un cycle à douze étapes, chaque étape DOIT être ouverte, traitée et
validée avant de passer à la suivante. Quand une étape ne produit aucun
effet, consigner le contrôle effectué et valider sa tentative. La clôture
et l’archivage final exigent les douze passages validés. Cette obligation
s’applique aux reprises, dispenses et clôtures administratives. Seules les
mesures natives attestées PEUVENT être attribuées aux passages.

Les tests qui écrivent utilisent l’atelier du RUN sous /tmp sur l’hôte.
L’étape 10 Nettoyage vérifie la restitution de tous les essais avant
publication ou clôture, y compris en revalidation RCAM ou RCAMP.

Sans publication ni livraison autorisée, CAB consigne à l’étape Versionning
la version courante ou son absence. Si une publication est autorisée plus
tard, appliquer le versionnage prévu avant l’effet. Le développeur a priorité
pour le numéro à retenir. Avec GIT ou GITF, NV conserve la version courante.
CICD et CICDF appliquent leur politique de versionnage et neutralisent NV.
