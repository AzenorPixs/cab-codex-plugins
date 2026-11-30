# Normalisation des sous-lots des changes

## Purpose

Définir la convention commune des sous-lots, la convergence globale portée par
ACL et le maintien ciblé assuré par les prompts préparant ou amendant des
changes. Cette capacité est documentaire ; elle ne lance aucune session
ni modification d’un projet consommateur.

## Requirements

### Requirement: Identité stable des sous-lots

ACL MUST définir le titre `<CODE>-SL<NN> — <Libellé descriptif>`, avec le
code de lot attesté du change et une séquence locale commençant à SL01.
Les identifiants MUST rester stables, uniques dans le change logique et
MUST NOT être renumérotés ou réutilisés, y compris après abandon.
La séquence MUST croître au-delà des numéros utilisés ou réservés et MUST
pouvoir dépasser 99 sans modifier les anciens identifiants.

#### Scenario: Ajout après un sous-lot abandonné

- **WHEN** SL01 et SL02 sont utilisés, SL02 étant abandonné
- **THEN** le prochain identifiant disponible est SL03 et SL02 reste réservé ; le numéro ne prescrit aucun ordre de réalisation.

#### Scenario: Code de lot non attesté

- **WHEN** le change ne possède pas de code attesté ou que son attribution est ambiguë
- **THEN** le support MUST conserver un repère technique provisoire et signaler la normalisation définitive en attente, sans inventer de code de lot ou de sous-lot définitif.

### Requirement: Rattachement aux tâches et preuves

Chaque sous-lot MUST identifier ses tâches, son objectif, son périmètre,
ses dépendances, ses critères de validation, son état documentaire et
les preuves disponibles avec leur date et leur portée. Il MAY contribuer
à plusieurs tâches d’un même change. Les groupes, identifiants, libellés,
cases et preuves des tâches existantes MUST être préservés.

#### Scenario: Validation d’une unité partielle

- **WHEN** un sous-lot est validé mais ne couvre qu’une partie des critères d’une tâche
- **THEN** cette validation MUST NOT suffire à cocher la tâche ; sa couverture restante demeure explicite.

#### Scenario: Préparation sans réalisation

- **WHEN** un sous-lot est préparé depuis les tâches autorisées
- **THEN** ses contrôles MUST rester futurs ; une validation ou preuve d’exécution absente MUST NOT être inventée.

### Requirement: Support de référence et traçabilité

Le support de référence MUST être une section du tasks.md existant ou,
si ce fichier manque, un support documentaire adapté explicitement proposé
et autorisé. Les noms historiques MUST rester traçables comme libellés ou
alias. Un second registre concurrent MUST NOT être créé.

#### Scenario: Normalisation d’une unité déjà nommée

- **WHEN** une unité possède un nom historique sans identifiant normalisé
- **THEN** la correspondance vers le nouvel identifiant MUST préserver le nom, les liens utiles et les rattachements aux tâches ; les preuves historiques restent inchangées.

### Requirement: Convergence globale portée par ACL

ACL MUST inventorier tous les changes actifs et archivés du périmètre,
présenter les correspondances et contenus proposés puis attendre la validation
explicite du volet de normalisation avant de régénérer ou compléter ses
supports. Un accord sur les codes ou la cartographie MUST NOT valider
implicitement ce volet. La convergence MUST préserver les exigences,
tâches, états de livraison et preuves historiques.

#### Scenario: Normalisation d’une archive

- **WHEN** le volet approuvé couvre un change archivé
- **THEN** les seules annotations rétrospectives datées et correspondances approuvées MUST être appliquées, sans réouverture, revalidation, modification des cases ou régénération des statistiques historiques.

#### Scenario: Couverture incomplète

- **WHEN** une partie du périmètre validé reste ambiguë, inaccessible ou non normalisée
- **THEN** ACL MUST restituer cette couverture partielle et MUST NOT déclarer la convergence globale terminée.

### Requirement: Maintien ciblé dans les prompts de session

ACSP, CGP, CISM/CISMP, GSCM/GSCMP, ISM/ISMP, PPSC/PPSCP, RCAM/RCAMP,
RSM/RSMP, SCM/SCMP et SPCM/SPCMP MUST lire la convention d’ACL et
l’appliquer aux sous-lots créés, affectés ou nécessaires dans leurs seules
écritures autorisées. Les variantes directes et pilotées MUST appliquer
le même contrat métier. Cette maintenance MUST NOT lancer ACL ou une
convergence globale ni étendre les autorisations du prompt.

#### Scenario: Amendement autorisé d’un change actif

- **WHEN** un prompt prépare ou amende des tâches dans son périmètre autorisé
- **THEN** il MUST maintenir les sous-lots concernés, leurs identifiants, rattachements, critères et preuves sans normaliser les autres changes.

#### Scenario: Revalidation limitée aux rapports d’une archive

- **WHEN** un prompt peut amender les rapports mais pas les tâches d’une archive
- **THEN** il MUST restituer le besoin de normalisation dans les sorties autorisées et MUST NOT annoter tasks.md ou lancer ACL.

### Requirement: Idempotence et absence d’exécution implicite

Une seconde exécution sur les mêmes sources MUST conserver les identifiants
et MUST NOT créer de doublon ou de réécriture inutile. La lecture ou la
modification des prompts MUST NOT exécuter leur processus.

#### Scenario: Convention ajoutée au corpus

- **WHEN** ACL et les prompts consommateurs sont mis à jour pour porter cette convention
- **THEN** les changes des projets consommateurs MUST NOT être modifiés par cette seule opération documentaire.

### Requirement: Revue de fond et plan de convergence

ACL MUST examiner chaque unité du périmètre, ses tâches, dépendances, critères et preuves accessibles avec leurs sources, dates et portées. Si la revue ou ces vérifications restent incomplètes, ACL MUST présenter un plan de convergence par fichier et unité, avec corrections identifiées, justifications, dépendances, validations et contrôles. Il MUST signaler les investigations et limites empêchant une liste complète. Ce plan MUST NOT autoriser d’écriture ni modifier les validations propres à ACL.

#### Scenario: Revue incomplète avec écarts identifiés

- **WHEN** une unité possède une dépendance ou une preuve non vérifiée
- **THEN** ACL présente les vérifications et corrections identifiées par fichier, les conditions de reprise et les contrôles de clôture, sans déclarer la revue globale achevée.

#### Scenario: Source inaccessible

- **WHEN** une source nécessaire à la revue est inaccessible
- **THEN** ACL identifie les unités et fichiers affectés, les investigations nécessaires et la limite de couverture, sans inventer de correction ni prétendre la liste exhaustive.

#### Scenario: Achèvement de la revue

- **WHEN** chaque unité du périmètre, ses dépendances et ses preuves ont été examinées et que les écarts identifiés sont résolus et vérifiés
- **THEN** ACL peut conclure à la revue globale achevée en citant ses preuves et sa couverture, sous réserve des autres conditions de clôture applicables.

### Requirement: Audit ciblé des références de lot

Lors d’un audit ciblé, ACSM/ACSMP MUST comparer les codes de lot et sous-lots
du change à `DEVELOPMENT_MAP.md`, au `BATCH_CODES.md` exploitable, aux
artefacts OpenSpec et à la convention ACL. Ils MUST distinguer codes attestés,
non attribués ou ambigus et déterminer si des sous-lots sont requis au
périmètre. La carte et le registre MUST rester subordonnés aux spécifications
et preuves.

#### Scenario: Audit d’un change actif

- **WHEN** ACSM/ACSMP audite un change actif
- **THEN** il confronte les références de lot et sous-lots pertinentes aux sources disponibles et rapporte les écarts.

#### Scenario: Code non attribué ou sous-lot non requis

- **WHEN** le change n’a pas de code attesté ou qu’aucune unité de sous-lot n’est nécessaire
- **THEN** l’analyse signale l’attribution en attente ou le caractère non applicable, sans inventer de code ni déclarer un défaut.

### Requirement: Lecture seule et préservation des archives dans l’audit

L’audit ACSM/ACSMP MUST rester en lecture seule et MUST NOT allouer ou corriger
un code, normaliser des sous-lots, modifier des fichiers ou lancer ACL.

#### Scenario: Audit d’un change archivé

- **WHEN** ACSM/ACSMP audite un change archivé
- **THEN** il rapporte les correspondances et écarts avec leur portée historique, sans rouvrir le change ni requalifier ses preuves.
