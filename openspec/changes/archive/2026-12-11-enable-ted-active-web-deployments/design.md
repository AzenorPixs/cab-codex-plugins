## Contrat du déploiement

L’adaptateur est défini par le déploiement et autorisé sur l’hôte. Il déclare le périmètre source, la construction en atelier, le répertoire publié, le manifeste de version et le témoin HTTP. Les paramètres du RUN sélectionnent les fichiers à modifier et les recettes applicables dans ce périmètre. Aucun identifiant de projet, de change, de session ou de route ne participe à la logique d’activation.

La construction s’exécute sous l’identité du RUN en environnement isolé. L’activation publie exclusivement les fichiers publics produits pour la révision qualifiée. Le remplacement atomique conserve la révision précédente et n’a lieu qu’après vérification de la préimage. La preuve HTTP relie le consommateur et la génération publiée entre deux lectures concordantes.

Une divergence ou une réponse perdue ne vaut pas absence d’effet. Le moteur conserve la réservation et rapproche les empreintes réellement présentes avant toute restauration. Le report s’appuie sur la recette et la revue de la révision toujours active.

## Provenance

- `qualify-cab-web-and-python-with-ted`, tâches 1.1 à 1.3 et 2.2, décrit la construction, la prévisualisation et la protection du candidat en atelier.
- `enforce-ted-live-host-first`, tâches 1 à 6, établit les preuves sur l’hôte actif, la restauration et le report conditionnel.
- `complete-ted-candidate-continuity-and-report`, tâches 2 et 3, établit la racine d’écriture et le rapprochement des preuves.
- `show-ted-preflight-outcome-in-cab-tracking`, tâches 1.2, 2.1 et 2.2, établit la projection du verdict de prévol.
