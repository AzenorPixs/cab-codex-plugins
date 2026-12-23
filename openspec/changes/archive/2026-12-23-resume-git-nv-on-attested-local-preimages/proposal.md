## Why

Une publication Git sous NV peut s'arrêter après le commit lorsque la copie principale contient encore des modifications locales importées dans le worktree isolé. CAB possède les préimages et le commit qualifié, mais la reprise Git NV n'admet aujourd'hui que les anciens conflits dus à des réservations étrangères.

## What Changes

Réutiliser le contrôle de projection sur préimages attestées pour la reprise administrative Git NV. Conserver le reçu initial, le commit, la version et les protections relatives aux forges.

## Capabilities

- Modifier `publication-cycle` pour couvrir une copie principale dont les modifications locales ont déjà été intégrées et qualifiées.

## Impact

Le moteur postcommit reprend le scénario de conservation du change archivé `recover-postcommit-worktree-projection` et la vérification des préimages de `resume-versioned-delivery-on-verified-projection`. Les archives conservent leurs autres exigences et leurs preuves. Le reçu 589 reproduit le défaut. La recette couvre également une livraison versionnée et le refus d'une préimage divergente.
