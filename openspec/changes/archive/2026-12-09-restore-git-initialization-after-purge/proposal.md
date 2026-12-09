# Réinitialisation de Git après la purge du dépôt

## Constat

La purge peut laisser un répertoire `.git` vide. La sonde renvoie alors un état
indéterminé, CAB conserve la valeur initialisée et le bouton disparaît de Forges.

## Changement

Traiter l’absence de `.git` et un répertoire `.git` dont le contenu peut être
vérifié comme vide comme un état non initialisé. Publier cette observation
depuis le rafraîchissement Git et accepter l’initialisation explicite dans un
répertoire vide. Conserver le dernier état connu quand la sonde ne peut pas
conclure.

## Périmètre

Le changement précise le contrat Git local de `system-platform`. La surveillance
récursive, les réglages Git et le contrat du premier commit restent couverts
par leurs archives respectives.
