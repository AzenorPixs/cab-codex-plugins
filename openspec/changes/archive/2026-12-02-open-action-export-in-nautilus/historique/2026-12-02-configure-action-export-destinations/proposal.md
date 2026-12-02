# Destinations d’export des actions

## Pourquoi

Les exports de prompts et de mandats doivent pouvoir viser deux dossiers
indépendants. Les administrateurs doivent pouvoir consulter directement les
fichiers d’export depuis la page Actions.

## Rapport OpenSpec

Aucun change actif ne couvre cet objectif. Le canon `action-catalog` contient
les exigences « Exporter les corpus et les révisions » et « Export unique des
familles d’actions ». Le change applique un delta unique à ces exigences.

- `2026-11-30-add-action-catalog` couvre l’aperçu et les conflits à la tâche 4,
  ainsi que l’import, la projection et la composition des actions. Conserver
  l’archive et ses preuves. L’évolution affecte la seule exigence d’export.
- `2026-12-01-purge-action-catalog-trash` reprend l’export conjoint à la tâche
  historique 9. Son remplacement intégral étendrait le périmètre à la purge,
  aux intégrations des mandats et à PROMPT. Il héberge deux rapports SGS
  historiques aux empreintes vérifiées. CAB bloque le retrait d’une archive
  qui héberge ces contributions. Conserver l’archive, son historique et ses
  preuves.
- Les archives de navigation, d’édition du catalogue et de retrait SGS
  couvrent les interfaces et procédures voisines. Elles demeurent des
  références historiques.

Le développeur a validé le change ciblé et l’explorateur intégré.
Aucun retrait d’archive n’est proposé.

## Changements

- Garder deux destinations par administrateur dans la configuration PostgreSQL.
- Router les exports vers le dossier de leur famille et conserver la confirmation.
- Ouvrir depuis chaque champ l’explorateur intégré du dossier correspondant.
