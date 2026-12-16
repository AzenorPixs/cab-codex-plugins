## MODIFIED Requirements

### Requirement: Réglages POSIX des projets en JSON

Les réglages POSIX de création MUST provenir de `/etc/cab/cab.json`, utiliser des chemins absolus, des identités POSIX existantes et s’appliquer aux nouvelles créations sans redémarrage. Pour créer un projet, la racine des projets MUST exister et être utilisable par le compte POSIX. CAB MUST conserver les droits et emplacements des projets existants.

#### Scenario: Champs et valeurs par défaut

- **WHEN** un administrateur ouvre Administration → Projets
- **THEN** CAB affiche les deux chemins à gauche, le compte et le groupe POSIX à droite.
- **AND** les colonnes s’empilent quand la zone de contenu est étroite et les associations de comptes suivent les réglages.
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

## ADDED Requirements

### Requirement: Licence par défaut administrée des projets

CAB MUST conserver une préférence globale de licence dans PostgreSQL et initialiser les installations à WTFPL. La préférence MUST être indépendante de la projection des réglages POSIX. La lecture et l’écriture MUST être réservées aux administrateurs.

#### Scenario: Consulter la préférence

- **WHEN** un administrateur ouvre Administration → Projets
- **THEN** le menu « Licence par défaut » figure à gauche et présente toutes les lignes de `licence` par nom, y compris les licences sans catégorie
- **AND** le menu indique la valeur enregistrée ou signale qu’elle est devenue indisponible

#### Scenario: Modifier la préférence

- **WHEN** un administrateur enregistre une licence présente au catalogue
- **THEN** CAB conserve le choix en PostgreSQL après rechargement et redémarrage
- **AND** la synchronisation des réglages POSIX préserve ce choix

#### Scenario: Refuser une écriture invalide

- **WHEN** une demande propose une licence inconnue ou provient d’une session dépourvue du droit administrateur
- **THEN** CAB refuse la demande et conserve la dernière préférence enregistrée
