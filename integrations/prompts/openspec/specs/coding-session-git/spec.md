# coding-session-git Specification

## Purpose

Définir les autorisations Git des prompts de codage directs et pilotés, ainsi
que la livraison SCM/SCMP par CAB avec incrément de version.
La session SCM/SCMP inclut le commit et la livraison CI/CD ; les autres
prompts conservent le commit sur demande explicite distincte. Les archives
conservent leurs preuves historiques.

## Requirements

### Requirement: Commit uniquement sur demande explicite du développeur

Hors SCM et SCMP, les prompts de codage directs et pilotés MUST NOT créer de commit sans
demande explicite du développeur, y compris via leurs sous-jobs ou outils.
Sans demande, les modifications MUST rester locales et l’absence de commit
MUST NOT bloquer la clôture ou le change suivant. Le prompt MUST NOT créer
automatiquement de tag ou de publication Git.

#### Scenario: Archivage sans demande de commit

- **WHEN** un prompt autre que SCM ou SCMP archive un change et vérifie ses rapports sans demande explicite de commit
- **THEN** le prompt conserve les modifications locales et rapporte « commit non demandé »
- **AND THEN** il ne crée automatiquement ni commit, ni tag, ni publication Git
- **AND THEN** l’invocation, la validation du périmètre, les variables Git et un accord de l’orchestrateur ne valent pas demande de commit

#### Scenario: Commit explicitement demandé

- **WHEN** le développeur demande uniquement un commit pour un périmètre défini, hors du contrat de session SCM/SCMP
- **THEN** l’agent direct ou l’orchestrateur lui-même en mode piloté réalise les contrôles applicables avant ce commit
- **AND THEN** il n’inclut pas implicitement les modifications préexistantes et ne déduit aucune autorisation de tag, push ou déploiement

### Requirement: Version toujours incrémentée pour une nouvelle livraison

SCM et SCMP MUST résoudre l’identifiant du projet cible depuis les sources
autorisées et vérifier la version courante et la convention d’incrément.
`<VERSION>` est un incrément de la version actuelle. Toute nouvelle livraison
MUST utiliser une version strictement supérieure.
Ils MUST NOT réutiliser la version courante, inventer une version non
vérifiable ou modifier `project.env` pour préparer les paramètres.

#### Scenario: Nouvelle version vérifiée

- **WHEN** la version courante et la convention du projet sont vérifiables
- **THEN** le paramètre VERSION respecte cette convention et est strictement supérieur à la version courante

#### Scenario: Paramètre manquant ou ambigu

- **WHEN** l’identifiant, la version courante ou la règle d’incrément n’est pas vérifiable
- **THEN** le prompt demande uniquement les informations manquantes avant toute livraison

### Requirement: Vérification des autres effets protégés
Avant la livraison le prompt MUST vérifier les effets indirects de la commande réellement appelée sur les fichiers protégés sans lire de secrets. Une écriture non autorisée ou un effet non vérifiable MUST suspendre la livraison concernée et être signalé.

#### Scenario: Effet non vérifiable
- **WHEN** les effets de la commande sur un fichier protégé ne peuvent être établis
- **THEN** la livraison est suspendue et l’incertitude est signalée.

### Requirement: Opérations Git de session confiées à CAB
CAB MUST enregistrer l’état Git initial et réserver les chemins avant écriture. CAB MUST indexer uniquement les fichiers de la session après validation dans son index isolé. Les travaux étrangers MUST être préservés.

#### Scenario: Une étape est vérifiée
- **WHEN** l’agent a modifié des chemins réservés et l’étape est contrôlée
- **THEN** CAB indexe ces seuls chemins dans l’index de la session

### Requirement: Livraison autorisée par CAB
Une livraison autorisée MUST être demandée à CAB avec une nouvelle version choisie par l’agent direct ou l’orchestrateur piloté. CAB MUST gérer le commit, le tag de version sans v, PROJECT_VERSION, les envois et les builds et releases DIU applicables. L’agent MUST suivre le même reçu sans rejouer un effet incertain.

#### Scenario: Livraison explicitement exclue
- **WHEN** le développeur exige une clôture sans livraison
- **THEN** le change est contrôlé et archivé et CAB libère les réservations sans commit, tag ni envoi

#### Scenario: Périmètre concurrent
- **WHEN** d’autres fichiers existent hors du mandat ou sont réservés par une autre session
- **THEN** CAB conserve ces fichiers et ne les inclut pas implicitement dans la livraison
