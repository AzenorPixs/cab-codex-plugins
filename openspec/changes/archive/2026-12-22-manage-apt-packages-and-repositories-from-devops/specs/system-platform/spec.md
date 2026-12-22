## ADDED Requirements

### Requirement: Catalogue autonome des paquets APT

CAB MUST présenter un catalogue authentifié de paquets APT gérés, distinct de l'inventaire système. Chaque paquet MUST être rattaché à un dépôt identifié. Le premier paquet est chatgpt, présenté comme Codex, avec un défaut absent lorsque son état local ne permet pas une adoption installée.

#### Scenario: Adopter Codex présent sur l'hôte

- **WHEN** dpkg détecte chatgpt installé au premier relevé
- **THEN** CAB affiche son état installé et la source APT OpenAI détectée

#### Scenario: Ajouter un paquet au catalogue

- **WHEN** un administrateur saisit un libellé, un nom de paquet exact et une éventuelle liste de paquets liés
- **THEN** CAB vérifie chaque paquet dans les index actifs et enregistre la provenance choisie en cas d'ambiguïté
- **AND** CAB affiche les liens dans la fiche de l'application

### Requirement: Opérations confirmées des paquets APT

CAB MUST vérifier et enregistrer le plan confirmé par l'administrateur puis observer l'état réel après l'opération. CAB MUST inclure les recommandations lors d'une installation ciblée et mémoriser les paquets liés qu'il a effectivement installés.

#### Scenario: Désinstaller une application avec des paquets liés

- **WHEN** un administrateur prépare la désinstallation du paquet principal
- **THEN** CAB propose uniquement les liens absents avant leur installation par CAB et qui ne sont plus requis ailleurs
- **AND** CAB montre les liens conservés avec leur motif et refuse tout retrait supplémentaire hors plan confirmé
- **AND** CAB conserve les données de configuration des paquets

#### Scenario: Conserver un lien partagé

- **WHEN** un paquet lié était déjà présent ou reste nécessaire à un paquet installé ou à une autre application CAB
- **THEN** CAB conserve le paquet lié et explique la décision

#### Scenario: Plan APT concurrent

- **WHEN** le plan change après confirmation
- **THEN** CAB demande une nouvelle confirmation avant mutation

### Requirement: Administration des dépôts APT

CAB MUST inventorier les sources actives de l'hôte et les définitions DIU, puis présenter leur URL, leur clé, sa validité connue et la date du dernier relevé. CAB MUST exposer aux administrateurs les actions Actualiser, Éditer, Activer et Désactiver et préserver le lien entre un paquet CAB installé et sa source.

#### Scenario: Créer une source signée

- **WHEN** un administrateur confirme l'URL du dépôt, l'URL de sa clé et les paramètres de la source
- **THEN** CAB vérifie le trousseau dédié et l'index signé avant activation
- **AND** CAB conserve la configuration précédente si la validation échoue

#### Scenario: Parcourir les paquets d'un dépôt

- **WHEN** l'utilisateur ouvre la fiche d'un dépôt
- **THEN** CAB présente les paquets de ses index avec recherche et dix lignes par page

#### Scenario: Dépôt nécessaire à une installation CAB

- **WHEN** une désactivation est demandée pour la source d'un paquet CAB installé
- **THEN** CAB protège la source et affiche le paquet concerné
