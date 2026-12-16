# Tâches

- [x] 1. Distinguer une lecture MCP expirée d’une mutation et borner la reprise du rattachement.
- [x] 2. Poursuivre la publication sur le même reçu quand le retrait peut être différé sur preuves.
- [x] 3. Réutiliser les contrôles dont les entrées concordent et reprendre un seul brouillon du journal.
- [x] 4. Qualifier les situations déclarées, les refus et OpenSpec. La vérification avec les déclarants suit l’activation.

## Vérifications

La recette ciblée utilise un cluster PostgreSQL temporaire et un dépôt Git local.
Elle vérifie l’échéance d’une lecture MCP, la restitution différée, la reprise sur
aperçu, la non-invalidation d’une preuve et le rapprochement du journal. Les
variantes de référence divergente et d’appel à effet conservent leurs protections.
