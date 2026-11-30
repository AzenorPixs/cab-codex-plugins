# Conception

## Portée du blocage

La relation entre changes indique un besoin à analyser ; elle ne prouve pas
que chaque opération consomme le livrable complet de l'autre change. Pour
chaque opération, relever le contrat, les données, la ressource ou la preuve
nécessaire et la phase exacte : conception, réalisation, tests locaux,
intégration ou validation finale. L'état de satisfaction et l'effet bloquant
sont distincts : un service peut rester absent sans empêcher les tests locaux.

## Réalisation avant intégration

Les interfaces, schémas et comportements utiles sont validés et suffisamment
définis pour ne pas inventer de contrat public ou d'exigence. Les doubles et
fixtures restent confinés aux contrôles locaux pertinents ; aucun contournement
de production ou faux propriétaire. Les critères exigeant le système réel
restent en attente. La tâche globale reste ouverte si elle inclut ces critères.
Un découpage interne conserve identifiants et critères ; toute modification
OpenSpec exige l'autorisation applicable et ne réduit aucune exigence.

## Décision et traçabilité

Examiner tâches, parties utiles et prérequis internes autorisés avant pause,
arrêt, exclusion ou statut global bloqué. Une inconnue n'empêche que les
opérations qui en ont besoin ; elle reste non vérifiable. Une décision métier,
permission ou réservation ne se simule pas. SCM garde son traitement des
extensions ; CISM/ISM gardent le choix explicite pause/arrêt après épuisement
du travail réalisable ; ACSP suit son mandat et son orchestrateur.

## Validation et versions

Contrôles documentaires par famille, scénarios de décision, correspondance
direct/piloté, encodage et liens ; OpenSpec strict sur le change puis sur
l'ensemble actif et canonique. Rapport de qualification dans ce change,
archivage et rapport SGS individuel. Chaque version de prompt augmente de
0.1 ; livraison projet visée 1.0.9 par DIU après réconciliation de l'inventaire.
La qualification documentaire ne prouve pas le comportement de futures
sessions ni une livraison distante.
