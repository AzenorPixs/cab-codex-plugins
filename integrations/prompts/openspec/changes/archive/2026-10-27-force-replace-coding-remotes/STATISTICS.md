### Agents de codage

| Modèle de LLM | Version | Fournisseur | Niveau de raisonnement | TTMT moyen | Tokens/seconde moyens | Temps de service (% total) |
|---|---|---|---|---:|---:|---:|
| GPT-6, déploiement exact non exposé | N/A | OpenAI | N/A | N/A | N/A | N/A |

### Agents orchestrateurs

| Modèle de LLM | Version | Fournisseur | Niveau de raisonnement | TTMT moyen | Tokens/seconde moyens | Temps de service (% total) |
|---|---|---|---|---:|---:|---:|
| Aucun agent orchestrateur identifiable : session SCM directe | N/A | N/A | N/A | N/A | N/A | N/A |

## 1. Statistiques générales et décisions

La télémétrie persistante complète de la session n'est pas exposée dans cette
interface. Les nombres de messages, tokens, coûts, compactions, appels d'outils
et durées de service sont donc `N/A`, et aucune moyenne ou part n'est estimée.

| Mesure | Valeur |
|---|---:|
| Prompts de codage direct et piloté alignés | 7 |
| Évolutions OpenSpec archivées | 2 |
| Approbations/refus d'autorisations | N/A / N/A (aucun refus d'autorisation identifiable) |
| Début de session | N/A — horodatage initial indisponible |
| Fin après archivage | 2026-10-27 15:41:14 UTC |
| Durée globale | N/A — heure de début indisponible |

Les sondes de TTMT et de débit n'ont pas été activées au début de la session.
Les données de l'agent sont `N/A`, sans estimation rétroactive.

| Quota Codex sur 7 jours | Horodatage | Utilisé | Réinitialisation |
|---|---|---:|---|
| Avant — début de session | N/A — relevé initial absent | N/A | N/A |
| Après — après archivage | 2026-10-27 15:41:14 UTC | 21 % | 2026-11-03 07:27:32 UTC |
| Différence après − avant | — | N/A — relevé initial absent | — |

Les quotas sont partagés par le compte. La différence n'est pas calculable sans
relevé initial et ne pourrait pas être attribuée à cette seule session en
présence d'autres tâches simultanées.

## 2. Types de messages et d'outils

La trace détaillée nécessaire pour agréger les types de messages, les
terminaisons, les outils et leurs résultats n'est pas disponible. Les appels
réussis ne sont pas assimilés à une approbation manuelle.

| Domaine | Nombre | Part | Réussis/approuvés | Refusés | Erreurs | Taux par résultat |
|---|---:|---:|---:|---:|---:|---:|
| Messages et outils — trace complète indisponible | N/A | N/A | N/A | N/A | N/A | N/A |
| Total | N/A | N/A | N/A | N/A | N/A | N/A |

## 3. Fichiers modifiés

Les fichiers ci-dessous ont été modifiés ou créés pour cette évolution. Le
nombre de tentatives d'écriture par fichier n'est pas reconstructible depuis la
trace disponible ; il est indiqué `N/A` plutôt que déduit.

| Chemin absolu | Tentatives | Part | Résultat observé |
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
| /home/devops/datas/prompts/openspec/specs/coding-session-git/spec.md | N/A | N/A | Mis à jour par archivage OpenSpec |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-force-replace-coding-remotes/proposal.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-force-replace-coding-remotes/design.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-force-replace-coding-remotes/tasks.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-force-replace-coding-remotes/specs/coding-session-git/spec.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-force-replace-coding-remotes/STATISTIQUES.md | N/A | N/A | Créé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/proposal.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/design.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/tasks.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/specs/coding-session-git/spec.md | N/A | N/A | Créé et archivé |
| /home/devops/datas/prompts/openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/STATISTIQUES.md | N/A | N/A | Créé |

## 4. Commandes

La trace exhaustive des commandes et de leurs occurrences n'est pas exposée ;
les totaux, pourcentages et familles complètes sont `N/A`. Les validations
OpenSpec finales ont réussi (`openspec validate --all --strict
--no-interactive`). Deux validations exploratoires ont signalé des scénarios
OpenSpec non alignés avec les exigences modifiées ; les deltas ont été corrigés
et la validation finale a réussi. La première archive a émis un avertissement
non bloquant sur les titres `Why` et `What Changes` de sa proposition ;
l'archivage a réussi. Aucun refus d'autorisation n'est identifiable.

| Famille | Occurrences | Part | Résultat |
|---|---:|---:|---|
| Shell, Python et commandes OpenSpec | N/A | N/A | Exécutées ; trace complète indisponible |
| Commandes refusées | N/A | N/A | Aucun refus de permission identifiable |
| Erreurs techniques | N/A | N/A | Échecs de validation intermédiaires corrigés ; aucun échec final |
| Total | N/A | N/A | 100 % des validations finales observées ont réussi |

## 5. Accès web

Aucun accès web n'a été effectué pendant cette session.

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
| Fin — après archivage | 2026-10-27 15:41:14 UTC |
| Durée globale (pauses et attentes incluses) | N/A — borne initiale absente |

Les deux évolutions OpenSpec sont archivées. `openspec validate --all --strict
--no-interactive` a réussi, les sept prompts suivent l'ordre archivage,
statistiques, nettoyage conditionnel, commit local, Forgejo, GitHub, GitLab, et
les chemins ignorés déjà suivis sont retirés de l'index sans supprimer leurs
copies locales. L'extraction initiale n'avait pas reconnu le nom d'auteur entre guillemets ;
les valeurs locales ont ensuite été fournies explicitement et la clôture SCM
reprend avec elles. Chaque base est évaluée indépendamment. Les valeurs
Forgejo et GitHub ont été fournies ; sans variables GitLab, seul le push
GitLab est non applicable. Au moment de finalisation de ces rapports, le commit
et les publications n'étaient pas encore exécutés. Les sondes périodiques
n'ont pas été activées ; quota initial et durée de session restent `N/A`.
