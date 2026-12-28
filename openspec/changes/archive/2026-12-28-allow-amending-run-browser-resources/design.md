## Admission

La commande run.browser_resources.amend exige une autorisation explicite, l’empreinte actuelle du cadrage et un identifiant de demande stable. Elle sérialise la mise à jour par le verrou du RUN. Quand un reçu existe, vérifier l’intention avant de restituer ce reçu. Sinon, contrôler le périmètre navigateur, la phase, l’autorité, les baux, les effets incertains et le gel.

L’amendement actualise uniquement les ressources permises et l’empreinte du cadrage. La prochaine tentative acquiert son lot via la fonction de réservation existante. Les sessions concurrentes conservent leurs baux et leur preuve de nettoyage.

## Provenance

- scope-resource-reservations-to-stage-attempts définit l’admission atomique et les protections du lot. Ses autres scénarios et preuves restent à la source.
- reconcile-local-browser-stage-leases et reconcile-external-browser-stage-leases définissent la restitution sur preuves. Cet amendement réutilise leur cycle sans transférer de bail.
- amend-ted-postgresql-resource-framing fournit le modèle de CAS et d’autorisation explicite. Son périmètre de migration et de contrôleur PostgreSQL reste conservé.
