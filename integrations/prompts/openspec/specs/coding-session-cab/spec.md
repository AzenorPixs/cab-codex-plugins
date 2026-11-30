# coding-session-cab Specification

## Purpose
Rendre CAB systématique pour les sept prompts de codage, avec profils direct et
piloté autonomes, rattachement réel, exceptions bornées et reprise protégée.

## Requirements

### Requirement: CAB obligatoire dans les sept processus de codage
SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP MUST utiliser le contrat CAB distribué
sur tout projet. SCM/CISM/ISM MUST rester directs ; SCMP/CISMP/ISMP/ACSP MUST
rester pilotés. Aucun autre protocole MUST être choisi à leur place. Les autres
processus MUST conserver leur contrat ; CAB MUST rester indépendant du compte,
du fournisseur et du modèle, sans copie de ses procédures dans les prompts.

#### Scenario: Projet proposant un protocole alternatif
- **WHEN** un de ces sept prompts est demandé dans un projet dont AGENTS propose un autre protocole
- **THEN** le processus applique CAB distribué, signale la divergence et ne modifie pas le cadrage local par déduction

#### Scenario: Compte root
- **WHEN** une session utilise le compte root ou un autre compte pris en charge
- **THEN** les identités et emplacements sont ceux du compte effectif, sans nom de compte codé en dur

### Requirement: Prévol et rattachement réels
Avant le codage, la session MUST vérifier le contrat actif, le profil et les
capacités CAB nécessaires, puis obtenir le rattachement de ses véritables
identités projet/session/RUN. Une identité ou capacité essentielle absente MUST
être signalée sans fabrication ni repli hors CAB. Le diagnostic autorisé MUST
rester possible ; un échec du seul agrégat statistique global MUST rester distinct.

#### Scenario: CAB absent
- **WHEN** le profil CAB nécessaire est absent ou incompatible
- **THEN** la session présente l’exception d’outillage et ne commence pas le codage hors CAB

#### Scenario: Notification push indisponible
- **WHEN** le rattachement et la boîte durable fonctionnent mais le canal push n’est pas qualifié
- **THEN** la session conserve les avis et les consulte selon CAB sans inventer une notification délivrée

### Requirement: Autonomie intégrale dans le mandat
Les choix nécessaires MUST être tranchés avant codage. Le codeur MUST réaliser,
tester, corriger et coordonner dans le mandat sans approbation intermédiaire.
Le parent MUST traiter seulement hors change, hors cadrage, outil absent,
consultation web et revue finale. Une session directe MUST conserver l’absence
d’orchestrateur ; aucune permission, ressource ou publication MUST être déduite.

#### Scenario: Test échoué dans le périmètre
- **WHEN** un essai du mandat échoue
- **THEN** le codeur le diagnostique et le corrige sans demander une validation par commande

#### Scenario: Préparation initiale
- **WHEN** une mission pilotée est confiée
- **THEN** les décisions requises, ressources et critères sont cadrés avant exécution, puis le parent attend les exceptions ou le dossier final

### Requirement: Reprise et clôture du seul RUN
La reprise MUST conserver identités, reçus, avis et effets protégés. Les RUN
historiques MUST suivre une adoption explicite à frontière sûre, jamais une
migration implicite. La clôture MUST appliquer le profil CAB courant au seul
RUN, après preuves et rapport, sans modifier les autorisations Git du prompt
ni propager les changements vers des consommateurs sans mandat distinct.

#### Scenario: RUN historique encore actif
- **WHEN** le corpus est mis à jour pendant qu’un RUN historique travaille
- **THEN** la livraison ne modifie ni ses permissions ni ses identités et sa migration reste une opération distincte

### Requirement: Référentiel du cadrage codeur piloté

Le cadrage codeur MUST avoir pour source ACSP.md dans le référentiel des
prompts, résolu par l'entrée ACSP de l'index indiqué dans DEVOPS.md du projet
cible. Une copie locale consommateur MUST NOT être présentée comme source.
AGENTS.md MUST conserver les règles générales et la délégation de principe ;
le contrat CAB distribué MUST conserver les procédures techniques.

#### Scenario: Source locale divergente
- **WHEN** un consommateur possède une copie locale de règles pilotées
- **THEN** le cadrage codeur reste résolu depuis l'entrée ACSP du référentiel,
  sans créer de protocole local concurrent ni lancer une session par lecture

### Requirement: Validation initiale des écritures OpenSpec déléguées

Avant écriture, le codeur MUST présenter fichiers et modifications et attendre
la validation explicite de l'orchestrateur dans le cadrage initial. L'accord
MUST rester borné aux spécifications validées, à ses conditions et à l'absence
de révocation. Le codeur MUST NOT auto-valider ses modifications ni étendre
le périmètre. Commit et push MUST conserver leurs autorisations distinctes.

#### Scenario: Écriture couverte par le mandat autonome
- **WHEN** l'écriture proposée est couverte par le cadrage initial explicitement
  validé et ses conditions restent réunies
- **THEN** le codeur l'effectue sans validation intermédiaire supplémentaire,
  les exceptions et la revue finale de CAB restant applicables

#### Scenario: Délégation révoquée
- **WHEN** le développeur limite ou révoque la délégation
- **THEN** l'accord antérieur ne peut pas autoriser les écritures exclues

### Requirement: Récupération bornée sans rejeu incertain

Une référence inaccessible ou incohérente MUST être diagnostiquée sans
inventer d'autorisation ni relancer un effet incertain. Les récupérations
MUST rester déjà autorisées ; les travaux indépendants autorisés MAY continuer.
Une correction hors mandat MUST suivre la validation ou l'exception applicable,
sans extension implicite du périmètre.

#### Scenario: Effet dont le résultat est inconnu
- **WHEN** une opération pilotée ne possède pas de preuve de résultat
- **THEN** le codeur suit la réconciliation du contrat au lieu de rejouer l'effet

### Requirement: Statistiques de change prises en charge par CAB
Les rapports locaux STATISTICS.md des changes MUST rester la seule source de
vérité. CAB MUST les projeter dans PostgreSQL, avec historique et métriques
complètes sans inventer de valeur absente. CAB MUST gérer les générations de fin
et les globaux sans rédaction LLM ; le prompt SGS autonome MUST être retiré.

#### Scenario: Édition locale
- **WHEN** un change ou ses statistiques sont modifiés localement
- **THEN** la projection PG est synchronisée rapidement dans le sens local vers base, avec rattrapage quotidien aléatoire au plus24h pour toutes les sources

#### Scenario: Fin de change et global absent
- **WHEN** un change est archivé ou l’inventaire des sources est complet sans global
- **THEN** CAB génère ou amende ses rapports et le global automatiquement, conserve les sources manuelles et signale les lacunes sans dépendre du LLM

#### Scenario: Exclusion mutuelle et migration
- **WHEN** des opérations statistiques concurrentes sont demandées
- **THEN** CAB les sérialise dans PostgreSQL, conserve les effets incertains protégés et ne crée aucun verrou fichier ni moteur autonome contournant CAB

#### Scenario: Change ouvert sans codage
- **WHEN** un change ouvert n’a encore accueilli aucune session de codage
- **THEN** l’absence de STATISTICS.md est normale, aucun fichier individuel n’est créé et cet état ne constitue pas une lacune statistique

### Requirement: Absence de consignes de nettoyage des sessions et données CAB

Les sept prompts de codage MUST NOT demander, autoriser, vérifier ou relancer
le nettoyage ou l’effacement des sessions natives Codex/OpenCode ou de données
gérées par CAB.

#### Scenario: Fin d’une session de codage
- **WHEN** un prompt de codage atteint sa fin normale après les validations et rapports requis
- **THEN** il applique la clôture normale du RUN prévue par CAB sans demander le nettoyage ou l’effacement de la session native ou de données gérées par CAB

### Requirement: Conservation des procédures ciblées hors périmètre

La suppression des consignes visées MUST préserver le rattachement, la
coordination, les statistiques et la clôture normale requis par CAB, ainsi que
les procédures conditionnelles de suppression des rapports BLOCKER.md et
BLOCKERS.md.

#### Scenario: Suppression des rapports de blocage
- **WHEN** un prompt de codage traite un rapport BLOCKER.md ou BLOCKERS.md devenu obsolète après archivage
- **THEN** il conserve la procédure conditionnelle existante de suppression de ce rapport

#### Scenario: Nettoyage d’artefacts de tests
- **WHEN** une validation génère des artefacts temporaires propres aux tests, sans lien avec une session native ou des données CAB
- **THEN** les règles applicables de nettoyage de ces artefacts restent en vigueur
