# Éviter l’interblocage de la projection des étapes

## Why

Une validation d’étape écrit aussi la progression sur la session native après avoir verrouillé le RUN. La collecte statistique verrouille les mêmes objets dans l’ordre inverse. PostgreSQL peut alors annuler l’enregistrement d’une validation.

## What Changes

Projeter la progression uniquement par RUN pendant le traitement courant. Préserver la fonction utilisée par les migrations historiques. Qualifier la concurrence sur un PostgreSQL isolé et conserver les preuves de livraison précédentes.
