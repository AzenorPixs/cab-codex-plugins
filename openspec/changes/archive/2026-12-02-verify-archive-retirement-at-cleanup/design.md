## Étapes CAB

Le mandat contient les chemins canoniques des archives source et des
remplacements approuvés. L’étape 9 rattache les remplacements archivés.
L’étape 10 restitue les ressources, attend les retraits prouvés et fige
l’inventaire après leur recalcul SGS. La publication inclut les suppressions
et conserve leur provenance.

## Preuves

Un manifeste `historique/reprise.json` par archive de remplacement déclare
l’origine, chaque tâche source et cible, ainsi que l’opération CAB et le
document de preuve avec son empreinte. CAB vérifie le cumul des manifestes,
les tâches cochées et l’attribution des reçus d’exécution au RUN d’origine
ou au change de remplacement. Les preuves et deltas historiques sont
préservés dans le projet. Un seul remplaçant héberge chaque rapport historique
dans le manifeste SGS, qui reste compté une seule fois.

## Reprise

Le retrait et SGS partagent le verrou d’admission du projet. Une protection
observée avant le lancement disque reste sans effet. Une interruption
pendant la mutation exige la preuve du résultat avant reprise. Un recalcul
interruptible reprend sur le même reçu. Le parcours administratif du reçu
historique Export réexamine les chemins, les tâches, les opérations et les
empreintes avant d’autoriser sa continuation.
