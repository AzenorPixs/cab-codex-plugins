## ADDED Requirements

### Requirement: Résolution et transmission du cadrage ACSP

Dans CISMP et ISMP, l'orchestrateur MUST résoudre ACSP depuis le dossier et
l'index de prompts indiqués dans DEVOPS.md du projet réel, lire la source
courante intégralement et relever chemin, version, SHA-256 et longueur source.
Il MUST transmettre son contenu intégral à chaque session codeur avant tout
mandat métier, après les préconditions du protocole. Il MUST NOT supposer
une fourniture par le développeur, imposer un chemin de repli ou substituer
un résumé ou un chemin au contenu.

#### Scenario: Référentiel externe déclaré
- **WHEN** DEVOPS.md indique un dossier de prompts différent du projet
- **THEN** l'orchestrateur résout ACSP dans l'index de ce dossier et transmet la source courante complète à la session exacte.

#### Scenario: Résolution impossible
- **WHEN** le dossier, l'index ou la source ACSP ne peut pas être résolu ou lu
- **THEN** le travail métier de cette session attend et la limite est signalée sans inventer de source ; les autres travaux indépendants autorisés peuvent continuer.

#### Scenario: Transport nécessitant plusieurs parties
- **WHEN** le protocole autorisé impose plusieurs parties pour transmettre ACSP
- **THEN** leur ordre et leur complétude sont vérifiés avant le chargement de l'ensemble, sans résumé ni troncature silencieuse.

### Requirement: Chargement intégral vérifié avant mandat métier

L'orchestrateur MUST vérifier des traces natives accessibles de transmission
et de lecture complètes, corrélées à la session, au projet et à la source
(chemin, version, empreinte, longueur). Il MUST obtenir l'accusé du codeur
identifiant le cadrage et ses obligations. Il MUST NOT accepter cet accusé
seul, une empreinte recopiée ou une affirmation textuelle comme preuve de
chargement. Sans preuve concordante, il MUST retenir le premier mandat métier.

#### Scenario: Accusé sans trace vérifiable
- **WHEN** le codeur affirme avoir lu ACSP mais que la transmission ou la lecture complète n'est pas vérifiable
- **THEN** le premier mandat métier reste suspendu, sans fabriquer de reçu.

#### Scenario: Source et chargement concordants
- **WHEN** les traces complètes et l'accusé concordent avec la session et la source attendues
- **THEN** la barrière de cadrage est satisfaite sous réserve des autres autorisations ; l'empreinte ne constitue pas une preuve de compréhension.

#### Scenario: Amorçage sans autorisation métier
- **WHEN** le cadrage ou sa lecture est réalisé avant les mandats métier
- **THEN** cet amorçage ne vaut pas autorisation de coder ni d'accéder à des ressources supplémentaires.

### Requirement: Cadrage renouvelé et reprise contrôlée

Chaque nouvelle session codeur MUST recevoir son propre cadrage vérifié, même
si le RUN reste identique. À la reprise ou après compactage, l'orchestrateur
MUST vérifier session, source et présence des règles dans le contexte, puis
recharger si le contenu a changé ou si la preuve/connaissance est incertaine.
Une preuve toujours valable pour la même session et source MAY être réutilisée
après vérification. Une régénération de DEVOPS.md MUST entraîner sa relecture utile.

#### Scenario: Nouveau codeur dans le même RUN
- **WHEN** CISMP crée une nouvelle session codeur pour le change suivant
- **THEN** le cadrage est retransmis et revérifié avant son premier mandat métier ; le reçu d'une autre session ne suffit pas.

#### Scenario: Reprise inchangée et vérifiée
- **WHEN** la session et la source sont inchangées et que preuve et règles restent disponibles après reprise
- **THEN** le cadrage valide peut être conservé sans retransmission inutile.

#### Scenario: Source modifiée ou contexte perdu
- **WHEN** le contenu ACSP a changé ou que la preuve ou la présence des règles dans le contexte est incertaine
- **THEN** le cadrage courant est rechargé et revérifié avant le prochain mandat métier concerné.

### Requirement: Application suivie sans redéfinition du protocole

CISMP et ISMP MUST référencer le cadrage actif dans leurs mandats et vérifier
son application dans les comptes rendus. Un écart MUST suspendre les seules
opérations concernées jusqu'à correction et revalidation autorisées, sans rejeu
d'effet incertain. ACSP MUST compléter AGENTS.md et le contrat du pilotage
sans étendre les droits. Les mécanismes de transport et de preuve MUST rester
ceux du protocole résolu via AGENTS.md, sans commande ni API imposée ici.

#### Scenario: Écart constaté dans un compte rendu
- **WHEN** un compte rendu montre une opération contraire aux règles ACSP applicables
- **THEN** l'orchestrateur traite l'écart avant de poursuivre les opérations concernées sans élargir le mandat ni rejouer un effet incertain.

#### Scenario: Protocole technique différent
- **WHEN** le projet utilise un autre protocole de pilotage explicitement retenu
- **THEN** le même cadrage est exigé via ses mécanismes autorisés sans imposer CAB ou une route particulière.
