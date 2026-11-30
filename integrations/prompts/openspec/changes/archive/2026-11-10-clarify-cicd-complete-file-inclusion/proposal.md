# Clarifier l’intégralité du commit CI/CD

## Pourquoi

Les clauses actuelles garantissent les fichiers déjà versionnés mais ne
confirment pas l’inclusion des nouveaux fichiers non ignorés. Cette ambiguïté
permet une exclusion ponctuelle contraire à la livraison complète attendue.

## Changement

Inclure tous les fichiers suivis et leurs modifications ainsi que tous les
nouveaux fichiers non exclus par `.gitignore`, sans sélection selon l’origine,
l’auteur, l’ancienneté, la version ou le lien avec le change. Interdire les
exclusions supplémentaires, y compris temporaires. L’inventaire validé couvre
explicitement les fichiers nouveaux et les travaux préexistants.

## Portée

Les sept prompts SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP ; INDEX.md,
PROJECT.md, TECHNICAL.md, BUILD.md, README.md, CHANGELOG.md ; la capacité
`coding-session-git` et les seules notes de politique actuelle de GIT08.
DEVELOPMENT_MAP.md et openspec/BATCH_CODES.md reçoivent un amendement ciblé.
Les travaux préexistants inventoriés restent inclus dans la livraison 1.0.17.

Aucun changement des autorisations de déclenchement : SCM/SCMP incluent la
CI/CD ; les autres prompts attendent une demande explicite. Aucun changement
DIU, aucune propagation consommateur, aucun archivage de GIT08.

## Code de lot

Code non attribué. Attribution et normalisation définitive à traiter par ACL,
sans allocation automatique ni blocage du travail autorisé.
