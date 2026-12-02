---
name: sgs
description: Produire ou consulter les rapports SGS des changes sans reconstruire implicitement le global.
---

# SGS

SGS fait partie de CAB et suit la version du paquet. Les statistiques sont gérées par cab.service. Consulter statistics_change pour
la projection du STATISTICS.md local (source unique), statistics_project pour
le global et les jobs. statistics_sync demande le rattrapage au service, sans
calcul ni rédaction par le LLM. Le service génère/amende les rapports après
archive et maintient le global automatiquement, sous réservation PostgreSQL.

Le codeur ouvre/ferme ses périodes en autonomie. Les données absentes restent
N/A, les amendements manuels et historiques sont préservés. Un change ouvert
sans session de codage n’exige pas de rapport. Aucun prompt SGS externe, aucun
registre JSON global ni moteur local d’écriture ne sont nécessaires.

## Retrait d’une archive OpenSpec

Demander le retrait à CAB. Les prompts SCM, SCMP ou de factorisation déclarent
dans `run_begin.archive_retirements` le chemin exact de chaque archive autorisée
par le périmètre du RUN. La valeur associée est la liste des chemins exacts
des remplacements attendus. Une chaîne reste admise pour un seul remplacement
historique. Sans remplacement, seules les archives sans tâche validée sont
admissibles. En piloté, l’autorité responsable inscrit cette portée au cadrage.

Après Archivage, ouvrir l’étape 10 Nettoyage. CAB attend un reçu de retrait
et un recalcul SGS vérifié pour chacun des chemins approuvés. Le remplacement
porte `historique/reprise.json`, un objet indexé par chemin de l’archive
d’origine. Chaque entrée contient les champs `source` et `target` (numéros de
tâche sous forme de chaînes), `operation` (identifiant du contrôle CAB réussi),
`path` (fichier de preuve relatif au remplacement) et `sha256`. La couverture
de toutes les tâches validées est contrôlée au moment de l’effet. Avec plusieurs
remplacements, répartir les tâches sans doublon. Le Nettoyage précède la
publication du périmètre projet par CICDF.

L’outil `statistics_archive_retirement` utilise le même projet et RUN pour
`preview`, puis `remove` avec l’empreinte obtenue, `confirm=true` et un
`request_id` stable. En cas de retour perdu, lire `status` sur ce même reçu.
`PREPARED` autorise la continuation sur le même reçu après un nouveau contrôle.
`RETIRED` autorise `resume` pour reprendre le recalcul seul. `UNKNOWN` exige
une réconciliation avant tout nouvel effet. `COMPLETED` confirme le retrait
et le global vérifié. Le chemin de l’archive retirée sort du registre global.
Si le remplacement déclare la conservation dans `historique/sgs.json`, vérifier
`retained_statistics` dans l’aperçu, puis dans le reçu terminal. L’original est
compté seul pendant la coexistence. Après retrait, CAB vérifie et compte sa
copie sous le remplacement, avec le chemin d’origine et le SHA-256. Consulter
`historical_contributions` dans `statistics_project` après recalcul.

Un administrateur local peut aussi utiliser `cab sgs archive-preview --admin`,
puis `archive-remove --admin` avec `--archive`, `--project-id`, `--request-id`,
`--preview-digest` et `--confirm`. Consulter `archive-status` et, si nécessaire,
`archive-resume` avec les mêmes identifiants.
Pour un reçu historique protégé avant l’effet, `archive-reconcile --admin`
exige aussi le RUN d’origine, l’empreinte d’aperçu et la confirmation. CAB
vérifie l’absence d’effet et les preuves de reprise avant de continuer sur
ce reçu. Un effet lancé et incertain reste protégé.
