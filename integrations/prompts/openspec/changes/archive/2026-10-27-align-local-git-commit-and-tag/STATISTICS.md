### Agents de codage

| Modèle de LLM | Version | Fournisseur | Niveau de raisonnement | TTMT moyen | Tokens/seconde moyens | Temps de service (% total) |
|---|---|---|---|---:|---:|---:|
| GPT-6, déploiement exact non exposé | N/A | OpenAI | N/A | N/A | N/A | N/A |

### Agents orchestrateurs

| Modèle de LLM | Version | Fournisseur | Niveau de raisonnement | TTMT moyen | Tokens/seconde moyens | Temps de service (% total) |
|---|---|---|---|---:|---:|---:|
| Aucun agent orchestrateur identifiable : session SCM directe | N/A | N/A | N/A | N/A | N/A | N/A |

## 1. Statistiques générales et décisions

La télémétrie complète des messages, appels d'outils, tokens, coûts et temps de
service n'est pas exposée dans cette interface. Les valeurs indisponibles sont
`N/A` et ne sont pas estimées.

| Mesure | Valeur |
|---|---:|
| Prompts directs et pilotés mis à jour | 7 |
| Évolutions OpenSpec archivées | 1 |
| Refus d'autorisation | 0 identifiable |
| Début de la session | N/A — horodatage initial absent |
| Fin après archivage | 2026-10-27 16:49:59 UTC |
| Durée globale | N/A — horodatage initial absent |

Les sondes TTMT et de débit n'ont pas été activées au début de la session.

| Quota Codex sur 7 jours | Horodatage | Utilisé | Réinitialisation |
|---|---|---:|---|
| Avant — début de session | N/A — relevé initial absent | N/A | N/A |
| Après — après archivage | 2026-10-27 16:49:59 UTC | 22 % | 2026-11-03 07:27:32 UTC |
| Différence après − avant | — | N/A — relevé initial absent | — |

Le quota est partagé avec les autres tâches du compte ; aucune attribution de
sa variation à cette session seule n'est possible.

## 2. Types de messages et d'outils

Les comptes par rôle, type d'outil et résultat ne peuvent pas être reconstruits
sans la télémétrie persistante complète. Un appel réussi n'est pas assimilé à
une approbation manuelle.

| Domaine | Nombre | Part | Réussis/approuvés | Refusés | Erreurs | Taux par résultat |
|---|---:|---:|---:|---:|---:|---:|
| Messages et outils | N/A | N/A | N/A | N/A | N/A | N/A |
| Total | N/A | N/A | N/A | N/A | N/A | N/A |

## 3. Fichiers modifiés

Le nombre d'essais d'écriture par fichier n'est pas disponible ; les chemins
modifiés sont listés ci-dessous et les tentatives sont `N/A`.

| Chemin absolu | Tentatives | Part | Résultat |
|---|---:|---:|---|
| /home/devops/datas/prompts/SCM.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/ISM.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/CISM.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/SCMP.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/ISMP.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/CISMP.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/ACSP.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/TECHNICAL.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/INDEX.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/CHANGELOG.md | N/A | N/A | Modifié |
| /home/devops/datas/prompts/openspec/specs/coding-session-git/spec.md | N/A | N/A | Mis à jour par archivage |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/proposal.md | N/A | N/A | Archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/design.md | N/A | N/A | Archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/tasks.md | N/A | N/A | Archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/specs/coding-session-git/spec.md | N/A | N/A | Archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/STATISTIQUES.md | N/A | N/A | Créé |

## 4. Commandes

La trace exhaustive des commandes et de leurs occurrences n'est pas exposée.
Les validations OpenSpec du change et de tous les changes/specs ont réussi ;
l'archivage OpenSpec a réussi. Aucun test applicatif n'était applicable à cette
mise à jour documentaire.

| Famille | Occurrences | Part | Résultat |
|---|---:|---:|---|
| Shell, Python et commandes OpenSpec | N/A | N/A | Trace complète indisponible |
| Commandes refusées | N/A | N/A | Aucun refus d'autorisation identifiable |
| Erreurs techniques finales | N/A | N/A | Aucune validation finale en échec |
| Total | N/A | N/A | Les validations OpenSpec finales observées ont réussi |

## 5. Accès web

Aucun accès web n'a été effectué.

| Résultat | Nombre | Part |
|---|---:|---:|
| Accès approuvés | 0 | N/A — aucun accès |
| Accès refusés | 0 | N/A — aucun accès |
| Erreurs | 0 | N/A — aucun accès |
| Total | 0 | N/A — dénominateur nul |

Aucune URL n'a été visitée ou refusée.

## 6. Synthèse globale

| Durée de la session de codage | Valeur |
|---|---|
| Début | N/A — horodatage initial absent |
| Fin — après archivage | 2026-10-27 16:49:59 UTC |
| Durée globale (pauses et attentes incluses) | N/A — borne initiale absente |

La séquence Git est documentée dans les sept prompts : `git config --local`,
nettoyage des chemins déjà suivis ignorés, `git add .`, contrôle avec
`git diff --cached --quiet`, revue `git status --short`, commit et tag annoté.
Un index propre ne crée ni commit ni tag. Le message et le tag par défaut
reprennent l'horodatage local de référence. L'extraction de `project.env` accepte les
valeurs simples citées, sans exécuter le fichier. Les pushes distants restent
indépendants et le tag reste traité dans l'étape locale de cette évolution.
Le rapport est créé avant le commit/tag de clôture SCM ; leur résultat reste à
vérifier. Le quota initial et la durée sont `N/A` faute de relevés de départ.
