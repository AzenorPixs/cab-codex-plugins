## Why

Une interruption après émission de la demande de release Debian peut laisser le reçu en UNKNOWN alors que GitHub atteste le tag et que sa release est absente. La publication doit savoir reprendre ce cas à partir de preuves du même reçu.

## What Changes

- Observer le tag, la release, la configuration et le paquet du candidat d’origine.
- Relire les preuves à l’admission et avant le worker ciblé.
- Préserver les étapes acquises et refuser le remplacement d’un asset concurrent.
