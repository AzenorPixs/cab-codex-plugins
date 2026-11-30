# Statistiques — Publication Git des prompts de codage

## 1. Identification et périmètre

- Projet : Pixs PROMPTS (`prompts`).
- Session : SCM directe, sans agent OpenCode ni télémétrie pilotée.
- Change : `2026-10-27-align-coding-session-git-publication`.
- Archive : `2026-10-27-align-coding-session-git-publication`.
- Date de restitution : 27 octobre 2026.
- Périmètre : sept prompts de codage, documents de référence et spécification
  OpenSpec `coding-session-git`.
- Décisions appliquées : commit complet de l'état non ignoré, ordre local,
  Forgejo, GitHub, GitLab, lease protégé lié au SHA observé en cas de divergence,
  prompts agnostiques de tout outil propre à un autre projet.

## 2. Réalisation et fichiers

| Mesure | Valeur | Justification |
| --- | ---: | --- |
| Prompts directs modifiés | 3 | SCM, ISM, CISM |
| Prompts pilotés modifiés | 4 | SCMP, ISMP, CISMP, ACSP |
| Total des prompts modifiés | 7 | 3 + 4 |
| Documents de référence modifiés | 3 | TECHNICAL.md, INDEX.md, CHANGELOG.md |
| Total des documents sources modifiés | 10 | 7 + 3 |
| Spécification canonique créée | 1 | `openspec/specs/coding-session-git/spec.md` |
| Fichiers du change archivés | 5 | métadonnées, proposition, conception, tâches et delta de spécification |
| Rapport statistique créé | 1 | présent fichier |
| Total des chemins livrés ou modifiés | 17 | 10 + 1 + 5 + 1 |
| Fichiers de code applicatif modifiés | 0 | périmètre documentaire |
| Références à une commande ou dépendance de synchronisation externe dans les sept prompts | 0 | contrôle textuel ciblé réussi |

Les autres modifications déjà présentes dans l'arbre de travail ne sont pas
comptées comme réalisation de ce change. La règle de commit des prompts couvre
néanmoins l'état non ignoré complet du projet, conformément au périmètre validé.

## 3. OpenSpec et validation

| Mesure ou contrôle | Résultat observé |
| --- | --- |
| Change traité et archivé | 1 |
| Tâches cochées sur preuves | 7 sur 7 |
| Exigences canoniques ajoutées | 5 |
| Scénarios OpenSpec | 7 |
| Version des prompts | 7 prompts portés en 0.2 |
| Validation stricte ciblée avant archive | Réussie |
| Validation stricte de la spécification canonique après archive | Réussie |
| Validation stricte globale des spécifications | 2 réussies, 0 échouée |
| Validation des archives | 2 réussies, 0 échouée |
| `git diff --check` | Réussi |
| Contrôle UTF-8/LF, agnosticité, ordre, commit global et lease | Réussi sur les sept prompts |
| Bilan BLOCKER.md ou BLOCKERS.md dans cette archive | Aucun présent ; aucun nettoyage nécessaire |

L'archivage a signalé un avertissement non bloquant sur les en-têtes de la
proposition. La spécification créée contenait initialement un Purpose provisoire ;
celui-ci a été remplacé après archivage et la validation stricte canonique a
ensuite réussi. Aucun fichier de code ni test applicatif n'était concerné.

## 4. Activité des agents et décisions

Un agent Codex a exécuté SCM directement. Aucun sous-agent, RUN piloté, mandat
CAB ou outil de synchronisation externe n'a été utilisé. Le développeur a validé le périmètre puis a
confirmé l'agnosticité des prompts, l'inclusion systématique du projet complet
et l'ordre local, Forgejo, GitHub, GitLab.

| Mesure | Valeur | Motif |
| --- | --- | --- |
| Nombre exhaustif de messages et appels d'outils | N/A | Pas de collecte exhaustive de télémétrie pour cette session SCM |
| Durée de travail et durée d'attente | N/A | Pas de chronométrage fiable de la session |
| Tokens et coût | N/A | Mesures non fournies par les outils de cette session |
| Performances du modèle de codage | N/A | Aucun benchmark ni agent piloté exécuté |

## 5. Effets et limites de preuve

Le change ne modifie que des prompts, des documents de référence et
OpenSpec. Aucun test applicatif n'a été lancé. Les futurs prompts peuvent
remplacer une branche distante divergente par le SHA local avec
`--force-with-lease` si le SHA observé n'a pas changé ; les commits distants
absents du dépôt local peuvent alors être retirés de l'historique de la branche
ciblée. Une évolution distante après lecture du SHA doit faire échouer le lease
et bloquer la suite. Le présent rapport précède le commit et les publications
conditionnels de clôture ; leurs résultats sont restitués séparément.

## 6. Contrôle du rapport et clôture de l'archive

Contrôler les six sections, le décodage UTF-8 sans BOM, les fins de ligne LF,
les totaux 3 + 4 = 7, 7 + 3 = 10 et 10 + 1 + 5 + 1 = 17, ainsi que les sept
tâches cochées et les cinq exigences avec sept scénarios depuis les fichiers
présents. L'archive et la spécification canonique sont présentes. La vérification
de ce rapport ne relance ni l'archivage ni les validations déjà réussies.
