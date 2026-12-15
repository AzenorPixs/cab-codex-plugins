# Vérifier les écritures indexées dans une livraison cumulée

## Why

Une livraison complète peut conserver le travail d’un RUN clos tout en enrichissant les mêmes documents. L’index du RUN reste protégé si le rapprochement exige une égalité du fichier entier avec son ancien état.

## What Changes

Réutiliser la preuve du journal par change et vérifier la fusion exacte des autres blobs avec leur base privée et la livraison attestée. Conserver les protections et l’instantané privé. L’archive `complete-cab-session-finalization-autonomously` reste la preuve du rapprochement des modes et de la reprise du service.
