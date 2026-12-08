# Réconcilier une opération TED avant lancement

## Why

Une opération TED en file peut rester sans reçu lorsque le worker refuse la ressource déclarée ou constate l’expiration de sa réservation pendant l’attente. Le RUN ne peut alors plus changer de passage.

## What Changes

- Reconnaître la ressource TED corrélée à la réservation du passage.
- Enregistrer un échec terminal de prévol lorsqu’une opération encore en file n’a plus la réservation requise.
- Préserver les identifiants, les protections des opérations déclenchées et la possibilité de reprendre le RUN sur des contrôles nouveaux.

- Rebaser un candidat TED sous NV après une mise à jour commune de l’hôte et des sources, avant sa qualification.

## Impact

- Worker CAB et contrat de preuves des opérations du système.
- Incident `CAB-TED-OPERATION-WAITING-1937`.
