## Provenance

Le change ajuste le parcours de l’archive `2026-12-30-close-development-run-from-delivered-recovery`. Les preuves historiques de cette archive et les archives de reprise de publication restent conservées.

## Décisions

Le reçu de reprise autorise une préparation distincte. Chaque passage est ensuite ouvert et validé par une demande stable. Les étapes sans effet s’appuient sur le reçu lié, et l’étape Publication vérifie cette provenance. La clôture finale est établie après validation du dernier passage. La régularisation historique conserve le reçu précédent et le reçu de blocage. L’archivage final contrôle les couples ouverture-validation des tentatives actives.

## Contrôles

Vérifier l’ordre des ouvertures, le rejet d’une validation sans ouverture, l’idempotence, l’absence d’effets Git et CABU et le refus d’archiver un cycle incomplet.
