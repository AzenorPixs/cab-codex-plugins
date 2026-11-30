## Context

Le corpus impose déjà BLOCKERS.md à la clôture pour dépendance, puis une
nouvelle vérification lors de la sélection ou reprise. RDB ajoute une vue
transversale dédiée, sans modifier les sessions de codage ou leurs permissions.

## Goals / Non-Goals

Comparer les conditions d’arrêt de tous les changes ouverts aux preuves
accessibles actuelles et rendre les reprises potentielles visibles.
Ne pas reprendre de session, exécuter de test, corriger de bilan, modifier
la carte ou résoudre les dépendances pendant ce diagnostic.

## Decisions

- Code RDB : Réévaluation des dépendances bloquantes, version initiale 0.1.
- Mode direct seul ; DOPP peut recommander ce mode sans créer de variante.
- Périmètre par défaut : tous les changes ouverts hors archive ; couverture
  partielle annoncée en cas de restriction ou d’accès insuffisant.
- BLOCKERS.md reste le nom canonique ; reconnaissance des noms historiques
  singulier/pluriel sans distinction de casse, sans renommage ni doublon.
- Réemploi des quatre états de réalisabilité des prompts existants.
- DOP et DOPP portent le même inventaire et les mêmes conditions d’orientation.
- Un bilan manquant est une lacune de traçabilité, jamais une preuve de reprise.
- Restitution dans la conversation pour conserver une lecture seule stricte.

## Risks / Trade-offs

Les seules lectures locales peuvent laisser une disponibilité runtime
indéterminée : signaler le contrôle futur nécessaire au lieu de conclure.
Un bilan ancien ou contradictoire peut rendre une condition inconnue ;
garder les preuves historiques et ne conclure positivement que sur les unités
dont tous les prérequis sont vérifiés. Une pause ou une réservation reste
distincte de l’état technique et interdit de présenter la reprise comme acquise.

## Validation

Contrôles documentaires UTF-8/LF, unicité du sigle et fichier indexé,
parité DOP/DOPP, scénarios de dépendances, limites de lecture seule et
validation stricte OpenSpec du change. Pas de test applicatif pour ce corpus.
