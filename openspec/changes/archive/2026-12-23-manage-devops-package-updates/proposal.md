## Pourquoi

Les mises à jour des paquets gérés nécessitent une intervention par fiche. Le bandeau CAB présente uniquement la mise à jour de CAB et l’actualisation APT actuelle utilise les index déjà présents.

## Changements

- Présenter les mises à jour disponibles dans les trois catalogues et proposer un aperçu commun avant toute mise à jour groupée.
- Actualiser chaque catalogue à la demande et automatiquement à des échéances distinctes, espacées de 24 heures au maximum. Actualiser les index APT avant tout relevé demandé.
- Ouvrir depuis le bandeau un Overview regroupant jusqu’à quatre parcours disponibles, avec le logo de chacun.

## Capacités modifiées

- `system-platform` pour les pages Paquets, les opérations et la disponibilité dans le bandeau.

## Impact

Interface DevOps et bandeau, API authentifiée, moteurs APT, Github et Flatpak et planification du service système. Les échéances et reçus utilisent PostgreSQL. Les opérations existantes restent accessibles. Les archives antérieures sont conservées.
