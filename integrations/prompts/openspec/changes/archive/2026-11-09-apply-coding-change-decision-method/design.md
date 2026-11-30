# Conception — décision par unité et phase

## Décisions

La section « Méthode de décision par candidat » de SCM porte le contrat commun.
Les dix autres prompts concernés y renvoient depuis leur analyse des dépendances.
Sa lecture ne lance pas SCM et n'importe ni ses permissions ni sa livraison CI/CD.
Chaque processus garde ses phases, autorisations, sélection et décisions terminales.

La fiche contient candidat/tâches/unité, livrable et critères locaux, prérequis
actuels avec nécessité/satisfaction/preuves, phases et contrôles différés,
autorisations/réservations, risques de reprise et décision motivée/réexamen.
La priorité reste à la cible et aux contraintes explicites. Le classement sépare
prérequis actuels et finalisation différée ; plusieurs dépendances futures ne
rendent pas préférable une unité actuellement empêchée. L'effet de déblocage,
la valeur de l'unité vérifiable puis l'effort documenté restent considérés.

Un contrat utilisable doit établir les entrées/sorties, formats, comportements,
erreurs et invariants métier nécessaires aux critères locaux ; seuls les champs
applicables sont exigés. Source validée et portée sont identifiées. Un mock seul
ne prouve rien ; un comportement essentiel indécis reste à investiguer.
Une relation non consommée par les critères courants est explicitement sans
prérequis pour ce périmètre, sans quatrième qualification ni suppression historique.

Les trois qualifications formelles restent limitées à CISM/CISMP, ISM/ISMP
et ACSP dans ces pilotages. Sous SCMP, ACSP transmet le besoin, les preuves et
la phase dans la terminologie du parent, sans importer les nouvelles obligations.
Il ne décide jamais seul de pause, arrêt, clôture ou libération. CISMP/ISMP
attendent le choix pause/arrêt après épuisement ; SCMP traite les dépendances
et soumet les extensions, puis ne clôt que sur la décision applicable.

## Validation et limites

Revue de douze cas contrôlés sur les prescriptions, contrôle programmatique
transversal des références, invariants et différences parent/codeur, versions,
UTF-8/LF, liens et OpenSpec strict ciblé puis global. Aucun essai LLM délégué,
aucune session pilotée ou qualification réelle d'un projet consommateur n'est
induit. Les résultats documentaires ne démontrent pas le comportement de tous
les agents. Pas de nouveau framework ni de test miroir permanent.

## Retour

Correction documentaire ciblée sous autorisation, sans réécrire les preuves
historiques. Préserver les trois qualifications, les critères finaux et les
permissions ; aucun rollback Git automatique ou changement consommateur.
