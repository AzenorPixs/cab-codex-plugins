## MODIFIED Requirements

### Requirement: Réglages POSIX des projets en JSON

Les chemins et identités POSIX des projets MUST provenir de `/etc/cab/cab.json`. Les chemins MUST être absolus et les identités MUST exister. Pour créer un projet, la racine des projets MUST exister et être utilisable par le compte POSIX.

#### Scenario: Champs et valeurs par défaut

- **WHEN** un administrateur ouvre Administration → Projets
- **THEN** CAB MUST afficher à gauche les chemins des outils et des projets, les droits des dossiers puis ceux des fichiers non exécutables, et à droite le compte, le groupe, les droits des fichiers exécutables puis les extensions.
- **AND** les colonnes MUST s’empiler lorsque la zone de contenu est étroite et les associations de comptes MUST suivre les réglages.
- **AND** les valeurs de repli des chemins et des identités restent `/root`, `/root/projects`, `root` et `root`.
- **AND** les valeurs par défaut des quatre nouveaux réglages MUST être `2770`, `0770`, `0660` et `.sh,.bash`.

#### Scenario: Projection et changement local du fichier

- **WHEN** CAB démarre ou détecte une modification valide du fichier
- **THEN** CAB MUST projeter les valeurs effectives dans la table PostgreSQL `administration` et les diffuser via Electric sans rechargement.

#### Scenario: Réglage enregistré

- **WHEN** un administrateur enregistre des réglages valides à partir d’une révision courante
- **THEN** CAB MUST sauvegarder le JSON et diffuser la projection mise à jour aux autres administrateurs.
- **AND** les modes MUST être quatre chiffres octaux. Le mode des fichiers exécutables MUST autoriser l’exécution et celui des autres fichiers MUST retirer l’exécution. Les modes de fichiers avec des bits spéciaux MUST être refusés.
- **AND** la liste d’extensions MUST accepter les suffixes précédés d’un point et séparés par des virgules. Une liste vide MUST être acceptée.

#### Scenario: Fichier invalide ou projection temporairement indisponible

- **WHEN** une lecture du JSON échoue ou la projection PostgreSQL est indisponible
- **THEN** la dernière projection valide MUST être conservée et la synchronisation MUST reprendre lors d’une lecture valide et disponible.

#### Scenario: Accès au flux de réglages

- **WHEN** un utilisateur anonyme ou non administrateur demande le flux Electric des réglages
- **THEN** CAB MUST refuser la demande.
