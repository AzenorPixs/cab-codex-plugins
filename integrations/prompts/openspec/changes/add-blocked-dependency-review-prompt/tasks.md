## 1. Contrat et intégration

- [x] 1.1 Définir RDB en lecture seule avec inventaire exhaustif et comparaison des dépendances.
- [x] 1.2 Préciser les états, preuves, reprises partielles, pauses, réservations et bilans manquants.
- [x] 1.3 Ajouter RDB à INDEX et aligner les orientations DOP/DOPP sans exécution implicite.

## 2. Validation documentaire

- [x] 2.1 Vérifier encodage, liens, unicité du code et préservation des modifications préexistantes.
- [x] 2.2 Vérifier les scénarios du contrat et la parité des intégrations DOP/DOPP.
- [x] 2.3 Réussir la validation OpenSpec stricte ciblée et restituer les limites sans archivage.

## Preuves de validation — 8 novembre 2026

- Relecture du contrat et de ses treize scénarios : blocages levés, partiels,
  persistants, inconnus, bilans multiples/manquants, pauses et couverture partielle.
- Contrôles documentaires exécutés : huit fichiers UTF-8/LF, vingt-six sigles
  uniques avec fichiers présents, sections et orientations RDB identiques
  dans DOP/DOPP ; autres documents racine préexistants préservés.
- `git diff --check` : réussi.
- `openspec validate add-blocked-dependency-review-prompt --strict` : réussi
  avec le binaire déclaré dans DEVOPS.md ; nom court absent du PATH initial.
- Aucun test applicatif : corpus documentaire sans mécanisme de test dédié.
  Les scénarios ont été examinés sur le contrat, sans exécution métier de RDB
  sur un projet consommateur ni preuve de qualification opérationnelle.
- Change conservé ouvert, sans attribution de code, synchronisation canonique,
  archivage, commit, publication ou lancement de RDB.
