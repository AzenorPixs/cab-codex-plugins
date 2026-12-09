# Uniformiser les messages des agents CAB

## Motif

Le développeur doit pouvoir reconnaître le prompt, les mandats effectifs, l’étape et le résultat des actions dans les messages d’une session CAB.

## Modification

Le protocole distribué impose un préfixe fondé sur le rattachement et les reçus CAB. Les profils à douze étapes ajoutent le numéro et le libellé du passage. Entre deux tâches, chaque action observée tient sur une ligne avec son état.

## Périmètre

Le noyau, le skill CAB et le README portent la convention. Les interfaces du démon, les règles de validation des étapes et l’historique des reçus gardent leur fonctionnement. Le mandat de livraison est Git pour le change sous NV.
