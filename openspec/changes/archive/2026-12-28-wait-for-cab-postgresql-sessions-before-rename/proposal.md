## Pourquoi

CABU 4.30.0 a interrompu le paramétrage Debian alors qu’une connexion à un ancien rôle CAB était encore visible après l’arrêt du service. Le paramétrage a réussi à sa reprise après disparition de cette connexion.

## Modification

Attendre jusqu’à trente secondes la fermeture des connexions aux anciens rôles avant le renommage PostgreSQL. Exposer un diagnostic spécifique si une connexion reste ouverte.

## Périmètre

La conversion des rôles et la qualification PostgreSQL/Electric. Le RUN et le reçu CABU historiques restent consultables.
