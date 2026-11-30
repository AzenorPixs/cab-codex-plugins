# Tâches

## Repère provisoire de sous-lot

**add-acsm-batch-metadata-audit — code de lot non attribué** : unité
documentaire provisoire ; identifiant définitif en attente d’ACL. Ce repère
n’est ni un code de lot ni un identifiant SL définitif.

- Tâches : 1–3.
- Objectif : spécifier et intégrer l’audit ciblé en lecture seule des références
  de lot dans ACSM/ACSMP.
- Périmètre : contrats ACSM/ACSMP, spécification canonique, change OpenSpec,
  changelog, carte et registre.
- Dépendances : conventions ACL et spécification `change-sublot-normalization`
  consultées ; aucune dépendance d’exécution.
- Critères : codes attestés/non attribués/ambigus distingués ; sous-lots
  applicables seulement ; archives protégées ; aucune écriture ou ACL implicite.
- État : archivé ; critères documentaires et validations ci-dessous vérifiés.

## Tâches

- [x] 1. Ajouter l’exigence et les scénarios OpenSpec pour l’audit ciblé en
  lecture seule, en couvrant changes actifs, archives, codes non attribués et
  sous-lots non requis.
- [x] 2. Mettre à jour ACSM/ACSMP avec des responsabilités concordantes et
  incrémenter leurs versions.
- [x] 3. Vérifier OpenSpec strict, cohérence des contrats, UTF-8/LF, liens et
  absence de modifications hors périmètre ; mettre à jour les références
  documentaires concernées.

## Preuves de validation — 9 novembre 2026

- `openspec validate audit-acsm-batch-metadata --strict` : valide.
- `openspec validate --all --strict` : 9 éléments validés, 0 échec.
- `git diff --check` : réussi.
- Contrôle UTF-8/LF : onze fichiers modifiés ou créés valides, rapport compris.
- Revue des changements : ACSM/ACSMP, contrat OpenSpec, changelog, carte,
  registre et artefacts du change uniquement ; aucune attribution de code,
  normalisation globale ou modification d’un projet consommateur.
