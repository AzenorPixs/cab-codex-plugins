## MODIFIED Requirements

### Requirement: Maintenance POSIX des racines administrées

CAB MUST appliquer le compte, le groupe et le mode de la politique POSIX enregistrée aux dossiers et fichiers ordinaires des deux racines explicitement définies. Les valeurs de repli et les anciennes configurations sans politique persistée MUST NOT déclencher la maintenance. Les autorisations des ressources privées CAB hors de ces racines suivent leurs protections propres.

#### Scenario: Attributs au fil des événements et réconciliation quotidienne

- **WHEN** la politique est enregistrée puis qu’une entrée est créée, déplacée ou change d’attributs
- **THEN** CAB MUST appliquer les attributs voulus en temps réel et MUST effectuer une réconciliation récursive quotidienne.
- **AND** si les racines sont identiques ou imbriquées, CAB MUST effectuer un seul passage depuis la racine englobante.
- **AND** CAB MUST exclure les liens symboliques, les liens physiques multiples, les points de montage imbriqués, les métadonnées Git et les ressources privées protégées.

#### Scenario: Classement des fichiers

- **WHEN** CAB applique la politique à un fichier ordinaire
- **THEN** un suffixe configuré MUST imposer `0770`.
- **AND** sinon CAB MUST sélectionner le mode à partir de l’entrée de l’index Git du worktree pour un fichier suivi, et du bit d’exécution observé pour les autres.
- **AND** CAB MUST réévaluer les fichiers concernés par un changement d’index, différer le mode si l’index est indisponible ou en conflit et reprendre après une observation valide.

#### Scenario: Politique absente ou désactivée sur une ancienne installation

- **WHEN** CAB charge une installation dont les nouveaux réglages sont encore absents du JSON
- **THEN** les défauts MUST être affichés et CAB MUST attendre l’enregistrement de la politique avant toute opération de maintenance.


#### Scenario: Réactualisation à la demande

- **WHEN** un administrateur choisit « Réactualiser les droits POSIX » à côté d’« Enregistrer »
- **THEN** CAB MUST demander l’exécution immédiate d’une passe avec la politique déjà enregistrée et afficher son état et son résultat.
- **AND** CAB MUST rattacher une demande simultanée à la passe déjà en attente ou en cours.
- **AND** CAB MUST refuser l’exécution si la politique n’est pas enregistrée ou si le demandeur n’est pas administrateur.

#### Scenario: Heure de la passe automatique

- **WHEN** une nouvelle journée UTC commence avec une politique enregistrée
- **THEN** CAB MUST tirer et conserver un créneau aléatoire de cette journée, et lancer la passe au premier contrôle à compter de ce créneau.
- **AND** CAB MUST conserver le créneau et la preuve de passage après redémarrage.
- **AND** une passe manuelle terminée avant le créneau automatique MUST préserver la passe quotidienne. Une même passe MUST pouvoir satisfaire les deux demandes lorsque le créneau est déjà atteint.
