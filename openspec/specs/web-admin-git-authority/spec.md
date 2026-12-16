# web-admin-git-authority Specification

## Purpose

TBD - created by archiving change allow-web-admin-git-with-agent-reservations. Update Purpose after archive.

## Requirements

### Requirement: Autorité Git de l’administrateur Web
Une réservation de session de codage MUST NOT bloquer l’indexation des fichiers suivis ou la création d’un commit demandée par un administrateur Web authentifié. CAB MUST conserver les réservations des agents et sérialiser les opérations Git.

#### Scenario: Fichier suivi réservé
- **WHEN** l’administrateur confirme l’indexation des fichiers suivis modifiés et qu’une session en réserve un
- **THEN** CAB indexe le périmètre confirmé et conserve la réservation

#### Scenario: Commit Web avec réservations
- **WHEN** l’administrateur demande un commit manuel alors que des réservations actives existent
- **THEN** CAB exécute le commit Web selon ses autres contrôles Git habituels

### Requirement: Alignement manuel des branches depuis l’aperçu Git

Le bloc Git MUST afficher le nombre de branches locales, branche principale
comprise, à côté du nom de la branche principale configurée. L’aperçu des
branches MUST offrir l’action « Alignement des branches » aux utilisateurs
autorisés à exécuter cette action sur le projet.

#### Scenario: Parcours manuel

- **WHEN** un utilisateur autorisé déclenche l’alignement
- **THEN** CAB MUST inventorier, qualifier, intégrer si autorisé, retirer les espaces éligibles et vérifier le résultat
- **AND** l’aperçu MUST afficher pour chaque étape un succès, un avertissement ou un échec avec les motifs et effets constatés.

#### Scenario: Branche conservée

- **WHEN** une branche reste occupée, protégée, hors mandat ou insuffisamment qualifiée
- **THEN** CAB MUST la préserver et afficher le motif dans l’aperçu.

#### Scenario: Recalcul du compteur

- **WHEN** Git est sollicité pour le projet ou que survient le recalcul quotidien à une heure tirée au sort
- **THEN** CAB MUST recalculer le nombre de branches locales à partir du dépôt en lecture seule
- **AND** cette lecture MUST préserver les références, les branches et les worktrees.
