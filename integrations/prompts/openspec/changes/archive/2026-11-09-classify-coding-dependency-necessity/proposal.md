# Qualifier la nécessité des dépendances dans les sessions de codage

## Why

Le contrat livré en 1.0.9 limite déjà un blocage aux opérations qui consomment
la dépendance et permet une réalisation locale sur contrat validé. Il manque
une décision explicite et argumentée du LLM sur le caractère obligatoire de
chaque dépendance au moment du travail. Une relation déclarée entre changes
peut encore être interprétée comme une interdiction générale d'avancer.

## What Changes

- Introduire trois qualifications par opération et phase : `OBLIGATOIRE
  MAINTENANT`, `DIFFÉRABLE` et `À DÉTERMINER`.
- Exiger une justification synthétique fondée sur les spécifications, le code,
  les contrats, les contrôles et les preuves accessibles ; distinguer cette
  nécessité de l'état de satisfaction du prérequis.
- Encadrer la poursuite locale, les risques de reprise, les décisions réservées
  et les conditions de réévaluation avant l'opération réellement consommatrice.
- Préserver les rôles direct/piloté, les critères globaux et les choix terminaux.

## Capabilities

### Modified Capabilities
- `coding-session-coordination` : appréciation argumentée de la nécessité des
  dépendances dans CISM/CISMP, ISM/ISMP et ACSP uniquement.

## Impact

L'implémentation future concerne `CISM.md`, `CISMP.md`, `ISM.md`, `ISMP.md`
et `ACSP.md`, leurs versions, l'index et les descriptions devenues concernées.
SCM et SCMP restent exclus de cette nouvelle classification, y compris par
effet indirect d'une règle commune ou de la synchronisation du canon.
Les sous-jobs exécutés au sein de CISM/CISMP conservent ce contrat dans les
limites de leur mandat ; aucun autre prompt autonome ne l'acquiert implicitement.

## Périmètre de préparation

La présente livraison prépare les artefacts OpenSpec et leur suivi ; elle ne
modifie aucun prompt ni spécification canonique. Le change reste actif pour
une réalisation ultérieure explicitement demandée. Une validation OpenSpec
de ces artefacts ne constitue ni implémentation ni qualification en session réelle.

Sources : [contrat actuel](../../../specs/coding-session-coordination/spec.md),
[évolution précédente](../2026-11-09-scope-dependency-blocking-to-required-work/proposal.md),
[conception](design.md) et [tâches](tasks.md).
Code non attribué ; attribution ultérieure par ACL, sans code ou sous-lot inventé.

## Réalisation — 1.0.11

La préparation 1.0.10 ci-dessus est conservée comme historique. Les cinq
prompts sont réalisés avec leurs versions incrémentées ; les six exigences
sont synchronisées et le change est archivé. SCM/SCMP restent inchangés.
Les preuves et limites sont consignées dans VALIDATION.md et STATISTICS.md.
