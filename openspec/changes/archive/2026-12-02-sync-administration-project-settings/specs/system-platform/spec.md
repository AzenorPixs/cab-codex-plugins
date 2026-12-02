## MODIFIED Requirements

### Requirement: Réglages POSIX des projets en JSON

Les réglages POSIX de création MUST provenir de `/etc/cab/cab.json`, utiliser des chemins absolus, des identités POSIX existantes et s’appliquer aux nouvelles créations sans redémarrage. Pour créer un projet, la racine des projets MUST exister et être utilisable par le compte POSIX. CAB MUST conserver les droits et emplacements des projets existants.

#### Scenario: Champs et valeurs par défaut

- **WHEN** un administrateur ouvre Administration → Projets
- **THEN** CAB affiche dans l’ordre « Chemin absolu des outils de développements », « Chemin absolu des projets », « Compte POSIX » et « Groupe POSIX ».
- **AND** CAB utilise les valeurs explicites des clés `development_tools_root`, `projects_root`, `projects_user` et `projects_group`, avec respectivement `/root`, `/root/projects`, `root` et `root` pour chaque clé absente.

#### Scenario: Projection et changement local du fichier

- **WHEN** CAB démarre ou détecte une modification valide du fichier
- **THEN** CAB projette les réglages effectifs dans la table PostgreSQL `administration` et le navigateur administrateur reçoit les changements via Electric sans rechargement.

#### Scenario: Réglage enregistré

- **WHEN** un administrateur enregistre des réglages valides à partir d’une révision courante
- **THEN** CAB sauvegarde le JSON, actualise PostgreSQL et diffuse les valeurs modifiées aux autres pages d’administration ouvertes.

#### Scenario: Fichier invalide ou projection temporairement indisponible

- **WHEN** une lecture du JSON échoue ou la projection PostgreSQL ne peut pas être actualisée
- **THEN** la dernière projection valide est conservée et CAB reprend la synchronisation depuis le JSON à la prochaine lecture valide et disponible.

#### Scenario: Accès au flux de réglages

- **WHEN** un utilisateur anonyme ou non administrateur demande le flux Electric des réglages
- **THEN** CAB refuse la demande.
