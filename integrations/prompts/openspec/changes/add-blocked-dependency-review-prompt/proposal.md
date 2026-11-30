# Réévaluer les dépendances des changes arrêtés

Code de lot : non attribué ; attribution éventuelle par ACL après validation.

## Why

Les prompts de codage conservent les dépendances insatisfaites dans
`BLOCKERS.md` avant de clôturer une session bloquée. Leur reprise vérifie les
prérequis du candidat choisi, mais aucun prompt dédié ne compare tous les
changes ouverts arrêtés pour identifier les reprises désormais envisageables.

## What Changes

- Ajouter RDB, Réévaluation des dépendances bloquantes, diagnostic direct
  en lecture seule avec inventaire complet, comparaison datée et synthèse.
- Réutiliser les états de réalisabilité existants, distinguer pause,
  disponibilité et autorisation, sans exécuter de reprise.
- Inscrire RDB dans INDEX et dans les orientations conditionnelles de DOP/DOPP.
- Signaler les bilans absents lorsque l’arrêt pour dépendance est attesté,
  sans les créer ni considérer cette absence comme un déblocage.

## Capabilities

### New Capabilities

- `blocked-dependency-review`: contrat documentaire de RDB et orientation DOP.

### Modified Capabilities

Aucune capacité canonique existante n’est modifiée.

## Impact

Fichiers du corpus : RDB.md, INDEX.md, DOP.md et DOPP.md uniquement.
Aucune nouvelle dépendance, configuration, opération Git, session pilotée,
propagation ou modification de projet consommateur. Change créé sur
autorisation explicite du développeur le 8 novembre 2026 ; pas d’archivage
ni de synchronisation canonique demandés.
