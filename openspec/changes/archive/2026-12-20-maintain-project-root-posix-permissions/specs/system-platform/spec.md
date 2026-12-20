## MODIFIED Requirements

### Requirement: Réglages POSIX des projets en JSON

Les chemins et identités POSIX des projets MUST provenir de `/etc/cab/cab.json`. Les chemins MUST être absolus et les identités MUST exister. Pour créer un projet, la racine des projets MUST exister et être utilisable par le compte POSIX.

#### Scenario: Champs et valeurs par défaut

- **WHEN** un administrateur ouvre Administration → Projets
- **THEN** CAB MUST afficher les chemins à gauche et le compte, le groupe, les droits des dossiers, des fichiers exécutables, des fichiers non exécutables et les extensions à droite.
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


### Requirement: Accès effectifs sans politique de modes POSIX

Pour ses profils, états, preuves et ressources internes, CAB MUST utiliser
l’accès effectif accordé par l’OS. CAB MUST NOT refuser ces ressources selon
les bits POSIX ni normaliser leurs modes existants. L’authentification,
les identités de processus, l’intégrité des objets et les refus réels
d’accès MUST rester contrôlés sans exposer de credentials.

#### Scenario: Profil lisible aux droits hétérogènes

- **WHEN** le compte effectif peut lire son profil CAB régulier en 0770 ou autre mode
- **THEN** CAB MUST le charger sans chmod et utiliser son authentification normale

## ADDED Requirements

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
