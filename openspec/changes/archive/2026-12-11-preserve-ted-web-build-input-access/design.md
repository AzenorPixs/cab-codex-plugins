## Transfert des entrées

Le lecteur non privilégié exécute uniquement la collecte bornée des fichiers
ordinaires déclarés. Le service transfère les octets au compte du RUN dans
son atelier, sans exécuter de programme issu des sources sous le compte
propriétaire. Les chemins sortants, fichiers privés, liens et types spéciaux
sont écartés. Le constructeur reste isolé sous le compte du RUN.

Ce complément reprend les critères de prévol et de qualification active de
l’archive `enable-ted-active-web-deployments`, notamment ses tâches 1 et 4.
Les essais de bascule et de restauration de cette archive restent pertinents.

Le nouveau prévol d’un déploiement Web reste attaché au RUN qui a reçu le
refus. CAB conserve ce reçu et écarte uniquement la copie d’atelier
incomplète, après avoir vérifié l’absence d’opération et de réservation active.
