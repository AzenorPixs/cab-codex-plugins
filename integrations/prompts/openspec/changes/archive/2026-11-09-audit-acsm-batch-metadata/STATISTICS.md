# Statistiques du change

## 1. Statistiques générales et décisions

| Mesure ou élément | Valeur | Preuve ou limite |
| --- | --- | --- |
| Session native / RUN SGS | N/A | Aucun identifiant natif n’a été rendu disponible ; aucun identifiant n’est inventé. |
| Codeur | Codex | Session directe ; aucun orchestrateur déclaré. |
| Modèle, fournisseur, raisonnement | N/A | Métadonnées natives non disponibles. |
| Mesures de durée, tokens, cache et coût | N/A | Suivi SGS non initialisé à l’amorçage ; aucun relevé rétroactif fiable. |
| Décision | Ajouter l’audit ciblé en lecture seule des codes de lot et sous-lots dans ACSM/ACSMP. | Périmètre validé explicitement par le développeur. |

## 2. Types de messages et d’outils

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Messages et appels d’outils exhaustifs | N/A | Compteurs natifs non disponibles. |
| Orchestration | Aucune | Session directe. |
| Appels web | 0 | Aucun appel web effectué dans ce change. |

## 3. Fichiers modifiés

| Mesure | Valeur | Preuve |
| --- | --- | --- |
| Fichiers du change hors rapport | 10 | Deux prompts, changelog, carte, registre, canon OpenSpec et quatre artefacts archivés. |
| Rapport STATISTICS.md | 1 | Rapport individuel requis après archivage. |
| Total des fichiers touchés | 11 | Inventaire Git de la session ; dépôt propre à l’entrée. |

Fichiers : `ACSM.md`, `ACSMP.md`, `CHANGELOG.md`, `DEVELOPMENT_MAP.md`,
`openspec/BATCH_CODES.md`, `openspec/specs/change-sublot-normalization/spec.md`,
et les quatre artefacts du dossier `2026-11-09-audit-acsm-batch-metadata`.

## 4. Commandes

| Validation ou commande | Résultat | Preuve ou limite |
| --- | --- | --- |
| OpenSpec strict ciblé final | Réussi | `audit-acsm-batch-metadata` valide avant archivage. |
| OpenSpec strict global | Réussi, 9/9 | Aucun élément échoué. |
| `git diff --check` | Réussi | Aucune erreur d’espacement signalée. |
| Contrôle UTF-8/LF | Réussi, 9 fichiers | Aucun BOM ni CR détecté. |
| Archivage OpenSpec | Réussi | `openspec archive audit-acsm-batch-metadata --yes`; deux exigences ajoutées au canon. |
| Total exhaustif des commandes / outils | N/A | Télémétrie native non disponible. |

## 5. Accès web

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Appels web, recherches et consultations | 0 | Aucun accès web effectué pour ce change. |

## 6. Synthèse globale

| Total ou état | Valeur | Preuve ou limite |
| --- | --- | --- |
| Tâches OpenSpec | 3/3 | Tâches et critères documentaires vérifiés. |
| Fichiers touchés | 11 | Rapport compris. |
| Validations OpenSpec strictes globales | 9/9 | État vérifié avant archivage. |
| Appels web | 0 | Aucun appel. |
| Total agrégé des messages, outils, commandes et tokens | N/A | Le suivi SGS n’a pas été initialisé au démarrage ; aucun total rétroactif n’est prétendu. |
| Commit et livraison CI/CD | En attente au moment de ce rapport | Clôture SCM prévue via `diu projects cicd prompts 1.0.16` en root. |
