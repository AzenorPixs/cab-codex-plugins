## MODIFIED Requirements

### Requirement: Catalogue autonome des paquets APT

CAB MUST présenter un catalogue authentifié de paquets APT gérés, distinct de l'inventaire système. Chaque paquet MUST être rattaché à un dépôt identifié. Le premier paquet est chatgpt, présenté comme Codex, avec un défaut absent lorsque son état local ne permet pas une adoption installée.

#### Scenario: Adopter Codex présent sur l'hôte

- **WHEN** dpkg détecte chatgpt installé au premier relevé
- **THEN** CAB affiche son état installé et la source APT OpenAI détectée

#### Scenario: Ajouter un paquet au catalogue

- **WHEN** un administrateur ouvre le catalogue APT
- **THEN** CAB affiche **Ajouter un paquet APT** immédiatement à gauche d’**Actualiser** dans la barre du catalogue
- **AND** le tableau n’est suivi d’aucun formulaire ou bouton de vérification pour l’ajout
- **WHEN** l’administrateur active **Ajouter un paquet APT**
- **THEN** CAB ouvre un Overview avec le nom de l’application, le nom exact du paquet APT et la liste facultative des paquets APT liés séparés par des virgules
- **AND** l’Overview rassemble la vérification dans les index actifs, le choix du dépôt en cas d’ambiguïté et la confirmation de l’ajout
- **AND** une fois l’ajout confirmé, CAB enregistre la provenance et affiche les liens dans la fiche de l’application

#### Scenario: Consulter le catalogue sans droit d’administration

- **WHEN** un utilisateur authentifié sans droit d’administration consulte le catalogue APT
- **THEN** CAB masque l’action **Ajouter un paquet APT**
