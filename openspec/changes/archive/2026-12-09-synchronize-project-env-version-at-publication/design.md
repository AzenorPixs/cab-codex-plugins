# Réservation et reçu de version locale

Le moteur CAB détient une réservation de projet à la tentative Publication, en plus de celle du Changelog. Le fichier de configuration reste local et protégé. L’empreinte retenue à l’admission interdit d’écraser une modification concurrente.

Le commit local établit la référence de la version. Le moteur aligne ensuite le scalaire et vérifie la projection publique avant le premier envoi. Un fichier déjà aligné est attesté sans écriture. Si le CAS échoue après le commit, le reçu conserve ce commit et bloque les effets externes. La préparation des fichiers publics du paquet et le contrôle de NV restent inchangés.
