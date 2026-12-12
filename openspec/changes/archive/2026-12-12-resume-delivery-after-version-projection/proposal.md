## Pourquoi

Une interruption entre la projection d’une version préparée et le premier commit peut laisser une livraison durable en état UNKNOWN avec un commit encore en attente. L’admission du commit non émis doit couvrir cet état muni de preuves.

## Changements

Étendre la reprise administrative existante aux deux états du commit non émis. Conserver les preuves originales et vérifier l’arrêt du worker, la préparation de version, les références et l’absence d’effets avant reprise.

## Impact

Moteur de publication CAB et contrat OpenSpec Publication. La règle s’applique sans identifiant de projet, de change, de session ou de livraison prédéfini.
