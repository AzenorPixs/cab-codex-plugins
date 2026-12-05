# Borner les réservations de ressources aux tentatives d’étape

## Why

Une réserve prise pendant un RUN peut aujourd’hui rester détenue durant une
étape qui ne l’utilise plus. La frontière doit être contrôlée par CAB pour
rendre immédiatement la ressource disponible et conserver la preuve de ce qui
a été modifié.

## What Changes

- Acquérir ensemble à l’ouverture les chemins à écrire et les ressources
  exclusives déclarés pour la tentative. Un fichier seulement lu est libre.
- Restituer automatiquement et sans notification les baux de la tentative
  sortante à chaque passage, retour ou redémarrage, et ceux de la dernière
  tentative lors du scellement de la clôture.
- Garder la protection d’un effet actif ou indéterminé et vérifier le nettoyage
  des bancs utilisés avant leur restitution.
- Versionner le profil des nouveaux RUN et préserver les profils historiques.

## Capabilities

### Modified Capabilities

- `resource-reservations` — propriété du lot, échéance, restitution et audit.
- `system-platform` — écritures, empreintes et index Git de session.
- `publication-cycle` — ouverture, concurrence, réitération et clôture.

## Impact

CAB, le client MCP, les tests PostgreSQL, le protocole distribué et la
documentation des réservations. Les preuves et tâches des archives
`unify-resource-reservations` et `reserve-only-active-source-writes` servent de
référence aux scénarios repris. Les archives sont conservées.
