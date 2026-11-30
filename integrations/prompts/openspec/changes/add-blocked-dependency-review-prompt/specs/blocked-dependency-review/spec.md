## ADDED Requirements

### Requirement: Inventaire des changes ouverts et bilans de blocage

RDB MUST inventorier tous les changes ouverts du périmètre hors archives,
reconnaître BLOCKERS.md et les variantes singulier/pluriel sans distinction
de casse, vérifier le motif d’arrêt et compter chaque change une seule fois.
Il MUST signaler les bilans absents et les accès non vérifiables séparément,
sans déduire d’une absence que les dépendances sont satisfaites.

#### Scenario: Plusieurs bilans pour un change

- **WHEN** un change possède BLOCKERS.md et blocker.md
- **THEN** RDB rapproche les preuves, signale les contradictions et compte un seul candidat sans renommer les fichiers.

#### Scenario: Arrêt attesté sans bilan

- **WHEN** tasks.md atteste un arrêt pour dépendance mais aucun bilan n’est présent
- **THEN** RDB signale BILAN DE BLOCAGE MANQUANT et utilise seulement les conditions prouvées, sans créer de fichier.

#### Scenario: Change inaccessible ou sans motif établi

- **WHEN** un dossier est inaccessible ou son arrêt pour dépendance n’est pas attesté
- **THEN** RDB restitue la limite de couverture ou l’exclusion motivée sans inventer d’absence ou de blocage.

### Requirement: Comparaison actuelle sur preuves

RDB MUST comparer chaque dépendance historique et sa condition de reprise
aux sources actuelles accessibles, par tâche et phase, avec dates et portée
des preuves. Il MUST qualifier chaque dépendance SATISFAITE, NON SATISFAITE
ou NON VÉRIFIABLE et examiner les nouveaux blocages et dépendances transitives
pertinentes sans boucle sur les cycles. Une coche ou un archivage seul
MUST NOT prouver la disponibilité nécessaire.

#### Scenario: Dépendance archivée sans preuve d’activation

- **WHEN** une dépendance est archivée mais la tâche requiert une activation non prouvée
- **THEN** RDB ne conclut pas que ce prérequis est satisfait et indique le contrôle manquant.

#### Scenario: Cycle ou preuve contradictoire

- **WHEN** des dépendances forment un cycle ou les sources se contredisent
- **THEN** RDB signale le cycle ou la divergence et conserve une conclusion non vérifiable pour les conditions non établies.

### Requirement: Synthèse de réalisabilité et reprise explicite

RDB MUST classer les candidats FINALISABLE, PARTIELLEMENT RÉALISABLE,
TOUJOURS BLOQUÉ ou ÉTAT NON VÉRIFIABLE, avec tâches accessibles et preuves.
Il MUST distinguer état technique, pause, réservation et autorisation.
Il MUST proposer le prompt d’origine lorsqu’il est identifié, sans créer
de session concurrente, ni déduire une réussite globale ou un droit de reprise.

#### Scenario: Tous les prérequis sont vérifiés

- **WHEN** tous les prérequis des tâches restantes sont satisfaits et aucun autre blocage n’est identifié
- **THEN** RDB classe le change FINALISABLE et propose une reprise explicitement demandée, sans annoncer de validation finale réussie.

#### Scenario: Seule une unité indépendante est accessible

- **WHEN** tous les prérequis d’une unité restante sont vérifiés mais une autre dépendance reste inconnue ou insatisfaite
- **THEN** RDB classe le change PARTIELLEMENT RÉALISABLE et nomme l’unité accessible et les tâches encore empêchées.

#### Scenario: Aucun travail accessible établi

- **WHEN** les dépendances établies empêchent tous les travaux restants ou que leur état ne peut être déterminé
- **THEN** RDB distingue TOUJOURS BLOQUÉ et ÉTAT NON VÉRIFIABLE selon les preuves et ne propose aucune reprise positive non étayée.

#### Scenario: Change techniquement accessible mais en pause

- **WHEN** les dépendances sont satisfaites mais une pause explicite ou une réservation demeure
- **THEN** RDB distingue cette contrainte de la réalisabilité et ne présente pas la reprise comme autorisée ou libre.

### Requirement: Diagnostic direct strictement en lecture seule

RDB MUST restituer son résultat dans la conversation sans écrire de fichier,
exécuter de test ou commande à effet, démarrer de session ou surveiller les
dépendances. Il MUST respecter les sources exclues et expliciter sa couverture,
ses totaux et les contrôles non réalisés. Il MUST NOT définir implicitement
une variante pilotée, modifier une archive ou reprendre un RUN.

#### Scenario: Contrôle opérationnel nécessaire

- **WHEN** établir la condition exige un test, une requête réseau ou un accès exclu
- **THEN** RDB laisse cette condition NON VÉRIFIABLE et décrit le contrôle futur nécessaire sans l’exécuter.

#### Scenario: Aucun candidat ou couverture partielle

- **WHEN** aucun candidat n’est identifié ou une partie du périmètre reste inaccessible
- **THEN** RDB restitue ses totaux et limites sans inventer de reprise ni annoncer une couverture complète.

### Requirement: Indexation et orientation conditionnelle DOP

INDEX MUST déclarer RDB avec un fichier unique. DOP et DOPP MUST examiner
les bilans des changes ouverts et recommander conditionnellement RDB pour
un arrêt pour dépendance attesté ou un besoin démontré de réévaluation.
Ils MUST distinguer bilan absent, bilan inaccessible et absence d’arrêt établi,
sans créer de fichier, lancer RDB ou assimiler le manque à une reprise possible.
DOPP MUST recommander le même mode direct sans inventer de variante.

#### Scenario: Bilan présent justifiant une réévaluation

- **WHEN** DOP ou DOPP identifie un change ouvert arrêté pour dépendance
- **THEN** il présente RDB avec sa cible et son résultat attendu, sans le lancer ni le rendre obligatoire pour les changes indépendants.

#### Scenario: Absence seule sans arrêt attesté

- **WHEN** aucun bilan n’existe et aucun arrêt pour dépendance n’est établi
- **THEN** DOP et DOPP ne recommandent pas RDB pour ce seul manque.
