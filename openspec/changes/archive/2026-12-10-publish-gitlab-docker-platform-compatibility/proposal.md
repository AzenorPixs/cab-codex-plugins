## Pourquoi

La publication Docker peut laisser un reçu incertain lorsque GitLab refuse une attestation OCI. CAB doit pouvoir publier le manifeste de plateforme déjà qualifié et vérifier son digest sur la forge concernée.

## Évolution

- Évaluer la version GitLab, celle du builder de l’image et le sujet de l’attestation OCI avant l’envoi.
- Publier la plateforme unique avec l’option Docker dédiée et vérifier le digest des références distantes.
- Conserver les preuves dans le reçu et réutiliser la réconciliation existante pour une reprise limitée à GitLab.

## Capacité

- `system-platform` couvre le prévol, la publication Docker et la réconciliation des reçus.
