## Context

Le reçu typé de clôture et le reçu complémentaire de cycle existent déjà. La sonde a produit un événement de refus attendu et est restée en prévol. Son cycle documentaire nécessite des tâches vérifiées et une archive source.

## Goals / Non-Goals

- Doter le même RUN d’un dossier OpenSpec et d’une archive vérifiable.
- Exécuter les contrôles de concordance, de protections et d’archive.
- Préserver l’état terminal, les reçus natifs et les protections du RUN.

## Decisions

1. Adapter le parcours de reprise par aperçu et empreinte. Déduire l’identité, la source, le refus et les tâches du RUN authentifié. Enregistrer un reçu documentaire séparé sur le même RUN.
2. Construire le dossier de sonde à partir des contrôles réellement exécutés, dans un répertoire temporaire adjacent à la destination. Faire apparaître l’archive complète par déplacement atomique. Un dossier concurrent non concordant bloque la reprise.
3. Vérifier la concordance du dossier et du reçu avant la transition d’archivage de session existante. Les étapes dispensées restent des dispenses. Les contrôles ordinaires d’archivage des changes de développement conservent leur chemin.

## Risks / Trade-offs

- Si l’écriture du reçu est interrompue après le déplacement, la demande corrélée vérifie et réutilise le dossier complet.
- Un effet incertain ou une archive concurrente suspend l’opération sans rejouer le prévol.
