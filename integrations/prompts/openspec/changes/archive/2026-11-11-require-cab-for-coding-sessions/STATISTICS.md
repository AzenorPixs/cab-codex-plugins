# Statistiques du change

### Agents de codage — relevé SCM-cab-systematic-20261111

| Modèle de LLM | Version | Fournisseur | Niveau de raisonnement | TTMT moyen | Tokens/seconde moyens | Temps de service (% total) |
| --- | --- | --- | --- | --- | --- | --- |
| non exposé | N/A | N/A | non exposé | N/A | N/A | N/A |

### Agents orchestrateurs — relevé SCM-cab-systematic-20261111

| Modèle de LLM | Version | Fournisseur | Niveau de raisonnement | TTMT moyen | Tokens/seconde moyens | Temps de service (% total) |
| --- | --- | --- | --- | --- | --- | --- |
| N/A | N/A | N/A | N/A | N/A | N/A | N/A |

## 1. Statistiques générales et décisions

### Relevé SCM-cab-systematic-20261111

Change archivé ; mesures limitées aux preuves de ce relevé.

Portée : cumulative.

Agent coder : codex, modèle non exposé, raisonnement non exposé.

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Durée globale | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Durée hors pauses et attentes | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tokens d’entrée | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tokens de sortie | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tokens de raisonnement | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tokens de cache lus | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tokens de cache écrits | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Total natif des tokens | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Compactions achevées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Demandes d’autorisation distinctes | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Demandes approuvées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Demandes refusées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Demandes expirées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Demandes annulées | N/A | Mesure absente ou périmètre exhaustif non identifiable |

| Élément documenté | Valeur | Preuve |
| --- | --- | --- |
| Mandat | SCM validé : sept prompts, CAB obligatoire, autonomie, versions propres et CI/CD1.0.20 ; projet prompts uniquement | Demande développeur et proposal.md archivé |
| Versionnement | SCM/SCMP/CISM/CISMP1.0.20 premières versions explicites ; ISM0.13, ISMP0.15, ACSP0.13 ; SESSION_COORDINATION1.4 | INDEX.md et CHANGELOG.md |

## 2. Types de messages et d’outils

### Relevé SCM-cab-systematic-20261111

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Messages des codeurs | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Messages utilisateur | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Messages assistant | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Appels d’outils des codeurs | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Appels terminés | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Erreurs techniques | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Appels en cours | N/A | Mesure absente ou périmètre exhaustif non identifiable |

| Élément documenté | Valeur | Preuve |
| --- | --- | --- |
| Acteurs | Session directe Codex ; aucun orchestrateur fictif. Collecteur native-source-unavailable, modèle/raisonnement non exposés et compteurs natifs N/A | Annexe native gelée et direct-start.json |

## 3. Fichiers modifiés

### Relevé SCM-cab-systematic-20261111

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Écritures effectivement exécutées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Fichiers distincts touchés par change | N/A | Mesure absente ou périmètre exhaustif non identifiable |

| Élément documenté | Valeur | Preuve |
| --- | --- | --- |
| Fichiers | Sept prompts, référence commune, index, cadrages, README, changelog, carte ciblée et spécifications ; DEVOPS préexistant inclus, non réécrit par la réalisation | VALIDATION.md et inventaire Git |

## 4. Commandes

### Relevé SCM-cab-systematic-20261111

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Commandes exécutées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Commandes réussies | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Commandes en échec | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tests exécutés dans le bilan final | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tests finaux réussis | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tests finaux échoués | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Fichiers ayant passé un contrôle syntaxique | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Validations OpenSpec standard réussies | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Validations OpenSpec standard échouées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Validations OpenSpec strictes réussies | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Validations OpenSpec strictes échouées | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Tâches OpenSpec prouvées et terminées | N/A | Mesure absente ou périmètre exhaustif non identifiable |

| Élément documenté | Valeur | Preuve |
| --- | --- | --- |
| Contrôles | Validateur documentaire et résolveur réussis ; sept spécifications canoniques strictes réussies après archivage ; aucun lien ou ancre cassé ; git diff --check réussi | output/scm/cab-systematic-20261111/validation.json et specs-after-archive.json |
| Limites des tests | Résolveur seul pour les variantes, pas sept sessions réelles. RUN direct CAB2.7.2 et boîte durable réellement vérifiés. Pas de test produit ou nouvelle recette runtimeCAB | VALIDATION.md, direct-inbox.json et cab-capabilities.json |
| Correction de contrôle | Exigence canonique de plus de500caractères condensée sans perte de critères après archivage ; contrôle strict final7/7 réussi | specs-after-archive.json |

## 5. Accès web

### Relevé SCM-cab-systematic-20261111

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Appels aux outils web | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Appels web réussis | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Recherches web | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Consultations web | N/A | Mesure absente ou périmètre exhaustif non identifiable |

| Élément documenté | Valeur | Preuve |
| --- | --- | --- |
| Web | N/A : aucun accès web documentaire ni consultation fournisseur pour réaliser le corpus | Périmètre local et journaux de cette session |

## 6. Synthèse globale

### Relevé SCM-cab-systematic-20261111

| Mesure | Valeur | Preuve ou limite |
| --- | --- | --- |
| Écritures de fichiers | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Commandes | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Web | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Autres outils | N/A | Mesure absente ou périmètre exhaustif non identifiable |
| Total | N/A | Mesure absente ou périmètre exhaustif non identifiable |

| Élément documenté | Valeur | Preuve |
| --- | --- | --- |
| Livraison | Rapport individuel vérifié puis tentativeDELTA ; publicationDIU1.0.20 et nettoyage ciblé duRUN contrôlés ensuite, reçus horsGit | output/scm/cab-systematic-20261111/ |
| Compatibilité | Autres prompts conservés ; aucune migration de session active ou propagation de copie locale. Notification push indisponible distincte de boîte durable fonctionnelle | SESSION_COORDINATION1.4 et contratCABdistribué |


### Télémétrie native et chronologie des modèles

| Rôle | Agent | Session | Mode |
| --- | --- | --- | --- |
| coder | codex | 01a1c9e3-bed3-7a52-abca-0ea08eaa71d9 | direct |

| Mesure | Valeur | Couverture |
| --- | --- | --- |

| Début | Fin | Modèle | Fournisseur | Raisonnement |
| --- | --- | --- | --- | --- |


<!-- CAB_SGS_SESSIONS_V1
{
  "format": "cab-sgs-1",
  "sessions": [
    {
      "contribution": {
        "agents": [
          {
            "agent": "codex",
            "model": "non exposé",
            "reasoning": "non exposé",
            "role": "coder"
          }
        ],
        "bounds": {
          "end": "1794421404.408",
          "start": "1794420779.359"
        },
        "breakdowns": {},
        "costs": {},
        "metrics": {
          "commands": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "commands_failure": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "commands_success": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "compactions": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "domain_command": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "domain_other": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "domain_total": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "domain_web": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "domain_write": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "duration": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "files_touched": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "messages": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "messages_assistant": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "messages_user": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "net_duration": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "openspec_standard_failure": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "openspec_standard_success": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "openspec_strict_failure": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "openspec_strict_success": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "permissions": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "permissions_approved": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "permissions_cancelled": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "permissions_expired": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "permissions_rejected": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "syntax_files": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tasks": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tests": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tests_failure": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tests_success": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tokens_cache_read": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tokens_cache_write": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tokens_input": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tokens_output": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tokens_reasoning": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tokens_total": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tools": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tools_completed": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tools_error": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "tools_running": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "web": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "web_open": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "web_search": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "web_success": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          },
          "writes": {
            "evidence": [],
            "reason": "Mesure absente ou périmètre exhaustif non identifiable",
            "state": "unavailable",
            "value": null
          }
        },
        "performance": [],
        "proof_ids": [
          "scm-cab-systematic-20261111"
        ],
        "sessions": [
          "01a1c9e3-bed3-7a52-abca-0ea08eaa71d9"
        ],
        "web_calls": []
      },
      "details": {
        "1": [
          {
            "label": "Mandat",
            "proof": "Demande développeur et proposal.md archivé",
            "value": "SCM validé : sept prompts, CAB obligatoire, autonomie, versions propres et CI/CD1.0.20 ; projet prompts uniquement"
          },
          {
            "label": "Versionnement",
            "proof": "INDEX.md et CHANGELOG.md",
            "value": "SCM/SCMP/CISM/CISMP1.0.20 premières versions explicites ; ISM0.13, ISMP0.15, ACSP0.13 ; SESSION_COORDINATION1.4"
          }
        ],
        "2": [
          {
            "label": "Acteurs",
            "proof": "Annexe native gelée et direct-start.json",
            "value": "Session directe Codex ; aucun orchestrateur fictif. Collecteur native-source-unavailable, modèle/raisonnement non exposés et compteurs natifs N/A"
          }
        ],
        "3": [
          {
            "label": "Fichiers",
            "proof": "VALIDATION.md et inventaire Git",
            "value": "Sept prompts, référence commune, index, cadrages, README, changelog, carte ciblée et spécifications ; DEVOPS préexistant inclus, non réécrit par la réalisation"
          }
        ],
        "4": [
          {
            "label": "Contrôles",
            "proof": "output/scm/cab-systematic-20261111/validation.json et specs-after-archive.json",
            "value": "Validateur documentaire et résolveur réussis ; sept spécifications canoniques strictes réussies après archivage ; aucun lien ou ancre cassé ; git diff --check réussi"
          },
          {
            "label": "Limites des tests",
            "proof": "VALIDATION.md, direct-inbox.json et cab-capabilities.json",
            "value": "Résolveur seul pour les variantes, pas sept sessions réelles. RUN direct CAB2.7.2 et boîte durable réellement vérifiés. Pas de test produit ou nouvelle recette runtimeCAB"
          },
          {
            "label": "Correction de contrôle",
            "proof": "specs-after-archive.json",
            "value": "Exigence canonique de plus de500caractères condensée sans perte de critères après archivage ; contrôle strict final7/7 réussi"
          }
        ],
        "5": [
          {
            "label": "Web",
            "proof": "Périmètre local et journaux de cette session",
            "value": "N/A : aucun accès web documentaire ni consultation fournisseur pour réaliser le corpus"
          }
        ],
        "6": [
          {
            "label": "Livraison",
            "proof": "output/scm/cab-systematic-20261111/",
            "value": "Rapport individuel vérifié puis tentativeDELTA ; publicationDIU1.0.20 et nettoyage ciblé duRUN contrôlés ensuite, reçus horsGit"
          },
          {
            "label": "Compatibilité",
            "proof": "SESSION_COORDINATION1.4 et contratCABdistribué",
            "value": "Autres prompts conservés ; aucune migration de session active ou propagation de copie locale. Notification push indisponible distincte de boîte durable fonctionnelle"
          }
        ]
      },
      "id": "SCM-cab-systematic-20261111",
      "input_sha256": "09b71cb47aeef1e9807534873a73230c523320590e533657871e31fa07abb464",
      "native_telemetry": {
        "format": "cab-native-sgs-1",
        "sessions": [
          {
            "agent": "codex",
            "binding": "codex-45adb790902bfa961abc19f1d75798b3a9a1aa708559161530bf2bb17c1bdfe3",
            "cab_direct": true,
            "change": "require-cab-for-coding-sessions",
            "collector": {
              "source": "codex-native",
              "status": "native-source-unavailable"
            },
            "coverage": {
              "ccab_claimed": "unavailable",
              "ccab_open": "unavailable",
              "ccab_resolved_retained": "unavailable",
              "ccab_total_retained": "unavailable",
              "command_wall_seconds": "unavailable",
              "commands": "unavailable",
              "commands_api": "unavailable",
              "commands_failure": "unavailable",
              "commands_success": "unavailable",
              "compactions": "unavailable",
              "cost_usd": "unavailable",
              "duration_seconds": "unavailable",
              "files_touched": "unavailable",
              "generation_seconds": "unavailable",
              "message_span_seconds": "unavailable",
              "messages": "unavailable",
              "messages_assistant": "unavailable",
              "messages_llm": "unavailable",
              "messages_user": "unavailable",
              "permissions": "unavailable",
              "preparation_seconds": "unavailable",
              "reasoning_span_seconds": "unavailable",
              "tests": "unavailable",
              "tokens_cache_read": "unavailable",
              "tokens_cache_write": "unavailable",
              "tokens_input": "unavailable",
              "tokens_output": "unavailable",
              "tokens_reasoning": "unavailable",
              "tokens_total": "unavailable",
              "tool_wall_seconds": "unavailable",
              "tools": "unavailable",
              "tools_llm": "unavailable",
              "ttft_seconds": "unavailable",
              "update_cutover_seconds": "unavailable",
              "update_preparation_seconds": "unavailable",
              "wait_seconds": "unavailable",
              "web": "unavailable",
              "web_open": "unavailable",
              "web_search": "unavailable",
              "writes": "unavailable"
            },
            "ended_at": "2026-11-11T18:23:24.408000+00:00",
            "events": 0,
            "host": "hvp1",
            "instance": "codex-01a1c9e3-bed3-7a52-abca-0ea08eaa71d9-uid1000",
            "metrics": {},
            "mode": "direct",
            "models": [],
            "project": "/home/devops/datas/prompts",
            "role": "coder",
            "run": "SCM-cab-systematic-20261111",
            "session": "01a1c9e3-bed3-7a52-abca-0ea08eaa71d9",
            "started_at": "2026-11-11T18:12:59.359Z"
          }
        ]
      },
      "scope": "cumulative",
      "state": "archived"
    }
  ]
}
-->
