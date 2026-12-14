## MODIFIED Requirements

### Requirement: Résolution authentifiée du catalogue CAB

CAB MUST résoudre le projet courant par le périmètre d’accès existant ou par la consultation depuis un chat Codex autorisé. Pour DOP, CAB MUST vérifier le contexte natif. La résolution MUST NOT lire DEVOPS.md pour localiser un prompt, écrire dans le catalogue ni ouvrir un RUN. LIST MUST retourner les métadonnées sans Markdown. Un code MUST retourner la révision active, son mode, sa version, son empreinte SHA-256, son Markdown et ses métadonnées d’exécution, ou une erreur explicite.

#### Scenario: Consulter depuis un projet autorisé sans rubrique Prompts

- **WHEN** la racine d’un projet autorisé est transmise avec LIST ou un code actif
- **THEN** le catalogue CAB répond indépendamment du contenu de DEVOPS.md du projet
- **AND** LIST n’affiche pas les corps Markdown et aucune consultation ne crée un RUN

#### Scenario: Action non disponible

- **WHEN** le projet est hors périmètre ou le code désigne un prompt absent, inactif ou supprimé
- **THEN** CAB refuse la résolution sans chercher une autre source

### Requirement: Consultation depuis un chat Codex autorisé

La résolution d’un prompt du catalogue standard et la lecture MCP des métadonnées MUST être possibles sans rattachement ni grant lorsque le profil Codex est actif et authentifié, que le projet est enregistré et `READY`, et que le chat natif correspond à la racine canonique du projet. Dans cette voie, le MCP MUST identifier le chat par le contexte natif de l’appel. CAB MUST NOT déduire la racine du chat des paramètres de la requête.

#### Scenario: Consulter depuis un nouveau chat

- **WHEN** un profil Codex actif et authentifié ouvre un chat à la racine canonique d’un projet historique ou nouvellement créé en état `READY`
- **THEN** un prompt actif se résout en mode direct ou piloté avec son texte, sa version, son SHA-256 et ses métadonnées d’exécution, et la lecture MCP retourne les métadonnées du projet
- **AND** l’accès ne dépend ni de l’association Web–Codex, ni du créateur Web, ni d’un rattachement ou d’un grant
- **AND** ces appels ne créent ni RUN, ni rattachement, ni association, ni autorisation

#### Scenario: Refuser un contexte hors périmètre

- **WHEN** le profil est inactif ou non authentifié, le projet est inconnu ou hors `READY`, ou que le contexte natif requis est absent, non vérifiable ou divergent de la racine canonique
- **THEN** CAB refuse la consultation même si la requête indique la bonne racine ou le bon identifiant

#### Scenario: Révoquer une autorisation

- **WHEN** un droit de consultation est retiré ou le compte est désactivé
- **THEN** la révocation s’applique aux opérations qui utilisent ce droit et la désactivation empêche toute consultation par le compte

#### Scenario: Isoler la consultation des opérations à effet

- **WHEN** un profil sans droits de travail peut résoudre un prompt et lire les métadonnées du projet
- **THEN** les contrôles existants continuent de s’appliquer à l’ouverture et à la reprise d’un RUN, à l’ajout et à l’activation d’un mandat, aux écritures, à la publication et aux opérations hôte
- **AND** la consultation du catalogue des mandats conserve ses propres règles

### Requirement: Attribution de consultation aux profils associés au créateur Web

CAB MUST gérer le droit révocable de consultation du projet pour les profils Codex admissibles associés à son créateur Web vérifié. CAB MUST réconcilier ces droits au passage à `READY`, à la mise à jour et après l’activation d’une association. La réconciliation MUST être idempotente et préserver les révocations explicites. La consultation native des prompts et des métadonnées MCP MUST rester indépendante de cette attribution.

#### Scenario: Créer un projet Web avec un profil associé

- **WHEN** un projet créé depuis le Web par un compte ayant une association vérifiée passe à `READY`
- **THEN** le profil associé obtient le droit de consultation existant, soumis aux contrôles de contexte et de racine sur les opérations qu’il couvre

#### Scenario: Rattraper un projet historique vérifiable

- **WHEN** CAB réconcilie un projet historique `READY` dont le créateur et les destinataires sont vérifiés et sans révocation applicable
- **THEN** CAB attribue le droit de consultation une seule fois
- **AND** le périmètre de travail, la modification du projet et le droit d’ouvrir un RUN restent indépendants de ce droit

#### Scenario: Révoquer un droit attribué automatiquement

- **WHEN** un administrateur révoque explicitement le droit de consultation d’un profil sur un projet
- **THEN** les relances et nouvelles associations ne le réattribuent pas automatiquement
