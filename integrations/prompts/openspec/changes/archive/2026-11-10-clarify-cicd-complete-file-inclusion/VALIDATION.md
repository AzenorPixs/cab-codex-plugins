# Validation documentaire — 10 novembre 2026

## Périmètre et critères

Les sept prompts de codage SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP portent
la même règle d’intégralité pour toute CI/CD complète autorisée. Les clauses
de déclenchement et les responsabilités direct/piloté restent préservées.
Code non attribué ; attribution et identifiants SL définitifs en attente d’ACL.

| Cas revu | Résultat observé |
|---|---|
| Nouveau fichier non indexé | Inclusion explicite dans les sept prompts et le delta Git |
| Nouveau dossier `.agents/` non ignoré | Inclusion ; interdiction d’exclusion temporaire |
| Travaux préexistants ou hors change | Inclusion après inventaire validé, sans sélection par version |
| Nouveau fichier ignoré | Exclusion `.gitignore` respectée ; aucun ajout forcé |
| Fichier suivi devenu ignoré | Modifications conservées ; aucun retrait d’index automatique |
| Suppressions et renommages suivis | Inclus dans la livraison complète |
| CISM/CISMP/ISM/ISMP/ACSP sans demande CI/CD | Aucune nouvelle autorisation automatique |
| Commit seul à périmètre explicite | Périmètre conservé, sans extension implicite |
| Filtre Git ou exclusion ajoutée | Interdit, même temporairement, pour réduire la livraison |
| Anomalie de sécurité | Livraison concernée suspendue pour décision, aucun secret divulgué |

La fixture Git temporaire a créé un dépôt isolé sous `.cab-tests/`, ajouté
huit chemins attendus avec `git add .` et confirmé l’absence du nouveau
fichier ignoré dans l’index. Le contrôle compare `--no-renames --name-only`
pour éviter l’ambiguïté de présentation des renommages. La première assertion
sur des contenus identiques a échoué sur cette présentation ; le contrôle
corrigé utilise des contenus distincts et réussit. Aucun artefact conservé.

## Commandes et résultats

- Vérifications Python ponctuelles des sept versions et clauses communes : exécutées et réussies.
- Fixture Git d’inclusion complète : exécutée et réussie après correction du contrôle de présentation.
- `openspec validate clarify-cicd-complete-file-inclusion --strict` : exécutée et réussie.
- `openspec validate independent-coding-session-git-publications --strict` : exécutée et réussie ; information transitoire sur les nouvelles exigences absentes du canon avant archivage du présent change.
- `openspec validate --all --strict` avant archivage : 9 éléments réussis, 0 échec.
- `git diff --check` : exécutée et réussie.
- Vérifications des liens locaux ajoutés et UTF-8/LF : exécutées et réussies.
- Compilation et tests navigateur : non pertinents pour cet amendement Markdown.

## Cohérence documentaire

| Document | État et preuve |
|---|---|
| AGENTS.md | Inchangé pendant ce mandat ; sections 6, 9, 10 et 12 respectées ; modifications préexistantes conservées |
| PROJECT.md | Résumé de livraison mis à jour : suivis et nouveaux non ignorés, sans exclusion ajoutée |
| TECHNICAL.md | Contrat Git et inventaire alignés, distinction du commit seul conservée |
| BUILD.md | Résumé de livraison et contrôles documentaires alignés |
| DEVOPS.md | Inchangé pendant ce mandat ; binaires OpenSpec, Git et Python et référentiel des prompts utilisés ; modifications préexistantes conservées |
| DEVELOPMENT_MAP.md | Entrée ciblée ajoutée pour le change, sans reconstruction globale |
| README.md | Résumé de livraison complète aligné |
| CHANGELOG.md | Entrée Unreleased ajoutée et sept nouvelles versions indiquées |
| openspec/specs/coding-session-git/spec.md | Synchronisation par archivage du delta validé ; preuve finale à compléter ci-dessous |
| Notes actuelles GIT08 | Proposition, conception, tâches et delta alignés ; contenu initial et coches historiques préservés ; aucun archivage GIT08 |

## Limites et livraison

Qualification documentaire et fixture Git locale uniquement ; aucun résultat
futur de session LLM ni activation de consommateur n’est déduit.
La livraison prévue inclut les 22 fichiers suivis modifiés à l’entrée,
SESSION_COORDINATION.md et les deux archives nouvelles préexistantes, ainsi
que les fichiers de ce mandat. Aucune exclusion supplémentaire n’est ajoutée.
La disponibilité des forges conditionne seulement leur publication respective.

Suivi direct SGS : inscription et source en file d’attente ; moniteur
indisponible (`direct-monitor-template-version-invalid`), notification native
indisponible. Les mesures non collectées restent N/A ; aucun pilotage OpenCode.

## Archivage et contrôle final

`openspec archive clarify-cicd-complete-file-inclusion --yes` : exécuté et
réussi le 10 novembre 2026 ; 3 tâches complètes ; 2 exigences ajoutées et
2 modifiées dans le canon, sans suppression ni renommage d’exigence.
Avertissement non bloquant : les titres français de la proposition ne
correspondent pas aux titres anglais attendus `Why` / `What Changes`.
Le delta et le canon sont valides ; aucun contournement de validation.

Après archivage : `openspec validate --all --strict` réussit sur 8 éléments,
sans information transitoire GIT08. Le canon contient les 2 nouvelles exigences
et les 2 amendements attendus. GIT08 reste actif, sans nouvelle coche ni archive.
Le gel natif SGS échoue avec `direct-tracking-unavailable` ; aucun instantané
natif complet n’est disponible et aucun compteur de la conversation antérieure
n’est attribué arbitrairement à ce change.

Rapport individuel `STATISTICS.md` produit par SGS CHANGE et vérifié : six
sections, UTF-8/LF, 3 tâches, fixture finale réussie et strict final 8/8 ;
aucun candidat résiduel. DELTA global refusé : `Schéma de registre incompatible ;
SGS manuel requis`. Couple global préservé ; mandater SGS séparément pour sa
reconstruction. Finalize direct échoue avec `direct-tracking-unavailable` ;
nettoyage de la liaison en file non vérifiable, sans suppression manuelle.
Aucun BLOCKER.md/BLOCKERS.md dans cette archive ; aucun bilan à supprimer.
