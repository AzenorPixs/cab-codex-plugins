# Réconcilier une livraison interrompue avant le premier effet

## Motif

Une erreur du worker peut laisser un reçu de livraison UNKNOWN alors que
ses étapes sont encore en attente. La reprise de l’admission et la reprise
du commit CICDF déjà engagé couvrent des frontières différentes.

## Évolution

Proposer un aperçu de réconciliation pour les reçus durables, y compris
Git seul avec version conservée. Attester la fin du worker, l’absence
d’intention d’effet et les références. Indiquer le premier passage à
reprendre, avec le RUN, le reçu et la preuve de réconciliation associés.

## Périmètre

Contrat agnostique du projet, de la version et du mandat. Préserver les
autres parcours de reprise et les protections du reçu incertain.
