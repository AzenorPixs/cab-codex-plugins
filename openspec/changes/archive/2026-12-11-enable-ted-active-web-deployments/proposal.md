## Pourquoi

Le contrat TED exige un essai du service actif avant report. La construction du frontend en atelier existe, mais elle ne dispose pas de l’étape qui lie les ressources Web générées au service actif. Cette lacune empêche un RUN TED de modifier un frontend compilé sans changer de parcours.

## Changements

- Qualifier une configuration d’adaptateur établie sur l’hôte et le consommateur HTTP actif.
- Lier construction, activation atomique, recette, restauration et report aux empreintes réellement observées.
- Fournir l’adaptateur du portail CAB et qualifier le même contrat avec un service indépendant.
- Conserver les protections et l’historique des profils TED existants.

## Périmètre

Moteur TED et déploiements Web générés. Les règles d’apparence du catalogue Actions seront traitées dans leur change dédié.
