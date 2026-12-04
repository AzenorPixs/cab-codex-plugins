# Cadrage CAB

Version : 0.0.3

Exécuter dans les chemins et sur les ressources autorisés. Respecter les contrôles, réservations, preuves et clôture du RUN.

Les tests qui écrivent utilisent l’atelier du RUN sous /tmp sur l’hôte.
L’étape Nettoyage vérifie la restitution de tous les essais.

CAB prend en charge le versionnage de toute session de codage par défaut. Le
développeur a priorité pour le numéro à retenir. À défaut, appliquer les
mandats en vigueur et la politique de version du projet. Pour un incrément,
mettre à zéro toutes les composantes suivantes. Le mandat NV conserve la
version courante lorsqu'aucun mandat CICD ou CICDF ne s'applique.
