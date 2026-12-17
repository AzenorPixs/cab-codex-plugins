# web-admin-git-authority Specification

## Purpose

Définir l’autorité Git de l’administrateur Web et les garanties de
convergence des branches et worktrees d’un projet.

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

#### Scenario: Inventaire exhaustif et convergence

- **WHEN** un utilisateur autorisé déclenche l’alignement
- **THEN** CAB MUST inventorier les branches locales, les worktrees enregistrés par Git et les rattachements CAB
- **AND** CAB MUST avancer sur chaque candidat éligible indépendamment des décisions attendues pour les autres candidats
- **AND** CAB MUST établir la convergence par relecture des références, rattachements et chemins, hors copie principale et travaux encore protégés.

#### Scenario: Worktree encore nécessaire

- **WHEN** un change est ouvert ou une session de codage est active ou en pause et requiert le worktree
- **THEN** CAB MUST conserver le worktree et sa branche et afficher la protection dans l’aperçu.

#### Scenario: Décision nécessaire

- **WHEN** une divergence, un contenu local à préserver ou une identité non établie empêche le retrait
- **THEN** CAB MUST montrer l’élément concerné, le motif et l’action requise, y compris les choix utiles à la décision
- **AND** CAB MUST reprendre le même reçu après résolution en vérifiant les preuves courantes.

#### Scenario: Recalcul du compteur

- **WHEN** Git est sollicité pour le projet ou que survient le recalcul quotidien à une heure tirée au sort
- **THEN** CAB MUST recalculer le nombre de branches locales à partir du dépôt en lecture seule
- **AND** cette lecture MUST préserver les références, les branches et les worktrees.

#### Scenario: Décision groupée sur les worktrees intégrés

- **WHEN** plusieurs worktrees intégrés exigent une décision de préservation
- **THEN** CAB MUST présenter les écarts non attestés par worktree et permettre une décision groupée sur les éléments sélectionnés
- **AND** CAB MUST revalider chaque élément séparément avant tout effet et préserver les autres décisions si un élément a changé.

#### Scenario: Verdict terminal visible

- **WHEN** le reçu d’alignement devient terminal
- **THEN** l’aperçu MUST signaler le verdict et les décisions restantes sans attendre le rafraîchissement de la projection Git.

#### Scenario: Décision ciblée avec comparaison des fichiers

- **WHEN** l’administrateur ouvre l’alignement et choisit une branche
- **THEN** CAB MUST distinguer les fichiers apportés par les commits et les écarts propres au worktree
- **AND** CAB MUST présenter les effets des choix admissibles avec ou sans fusion et lier la confirmation à la copie et aux révisions observées.
- **AND** CAB MUST afficher le chemin du worktree dont le dossier sera retiré.

#### Scenario: Ouverture depuis une origine HTTP non locale

- **WHEN** un administrateur ouvre « Aligner » ou sélectionne « Nouveau parcours » depuis une origine HTTP non locale autorisée
- **THEN** CAB MUST pouvoir créer un identifiant de reçu et afficher l’aperçu
- **AND** CAB MUST attendre une décision explicite avant toute mutation Git.

#### Scenario: Suppression sans fusion, sauvegarde incluse

- **WHEN** l’administrateur choisit de supprimer sans fusion avec la sauvegarde
- **THEN** CAB MUST indiquer que la sauvegarde du reçu sera effacée après la vérification du retrait
- **AND** CAB MUST demander confirmation de ce choix et afficher distinctement une purge achevée ou encore en attente.
