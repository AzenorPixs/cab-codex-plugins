# Conception

## Contrat commun

La livraison complète couvre l’état Git du projet, pas seulement les fichiers
modifiés pendant le mandat. Les nouveaux fichiers non ignorés sont inclus même
s’ils ne sont pas encore indexés. Les suppressions et renommages des fichiers
suivis restent inclus. `.gitignore` ne retire pas rétroactivement les fichiers
suivis ; aucun retrait d’index ou ajout forcé de fichier ignoré n’est demandé.

La règle s’applique lorsqu’une CI/CD complète est autorisée, sans donner cette
autorisation à un prompt qui ne la possède pas. Un commit seul avec périmètre
explicite conserve ce périmètre. L’orchestrateur reste l’exécutant du Git en
pilotage ; ACSP ne publie pas en parallèle.

## Exclusions et erreurs

Aucun filtre par chemin, exclusion temporaire, configuration Git d’ignore ou
modification de `.gitignore` ne doit réduire discrètement le contenu livré.
Les protections des secrets restent applicables : une anomalie suspend la
livraison concernée et appelle une décision explicite, sans exclusion inventée.

## Sources et dépendances

Le contrat validé et le corpus local suffisent à la réalisation documentaire.
La disponibilité des forges conditionne seulement la publication distante.
La qualification ne simule ni livraison distante ni comportement futur d’un LLM.

## Repli

Les changements sont des amendements Markdown réversibles par une modification
ultérieure ; aucun retour par réécriture d’historique n’est prévu. Les archives
et preuves antérieures restent conservées. Les versions propres aux sept
prompts sont incrémentées ; DIU porte séparément la livraison 1.0.17.
