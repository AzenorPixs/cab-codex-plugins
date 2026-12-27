## État du moteur

CAB observe le paquet Debian, le client et le dépôt système flathub. Un moteur absent ou incomplet rend les catalogues consultables en lecture seule. L’API vérifie à nouveau les prérequis lors des actions. Le clic propose un plan et l’interrupteur reflète le prochain état observé après exécution.

## Opérations système

Le plan d’activation réutilise la simulation APT, active les recommandations et sélectionne les intégrations graphiques d’après les bureaux installés et l’index APT. Le plan de retrait déclare les intégrations dépendantes et protège les autres paquets. CAB retire le paquet avec APT sans purge ni retrait automatique. Les plans et reçus existants servent à vérifier les changements concurrents. Une interruption après APT expose l’état physique et permet de compléter une activation après observation.

## Provenance

Les remotes configurés par Flatpak appartiennent à son installation système. Le catalogue conserve l’identifiant du remote choisi par application. Le repli de lecture des entrées historiques est flathub. Un nom de dépôt déjà attribué à une autre origine est un conflit. Les opérations existantes restent attachées à leur application et à la provenance vérifiée.
