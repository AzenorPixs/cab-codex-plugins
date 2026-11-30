## ADDED Requirements

### Requirement: Fiche de décision commune par candidat

SCM/SCMP, CISM/CISMP, ISM/ISMP, ACSP, SPCM/SPCMP, ACL et RDB MUST utiliser
la méthode de SCM sans importer ses permissions. Leur fiche MUST identifier
unité/tâches, livrable, critères et contrôles locaux, nécessité et satisfaction
des prérequis avec preuves, phases différées, permissions/réservations, risques,
décision motivée et réexamen. Chaque prompt MUST conserver ses autorisations
et son autonomie de sélection.

#### Scenario: Deux changes admissibles dans ISM
- **WHEN** deux changes sont admissibles après comparaison des fiches
- **THEN** ISM conserve la validation explicite applicable à la sélection multiple.

#### Scenario: Diagnostic en lecture seule
- **WHEN** RDB identifie une unité locale réalisable à partir de la fiche
- **THEN** il restitue ses conditions sans exécuter de test, écrire ou reprendre la session.

### Requirement: Classement séparant prérequis actuels et finalisation

Les onze prompts MUST respecter les contraintes impératives avant classement.
Ils MUST comparer la réalisabilité et les prérequis actuels, puis distinguer
les dépendances de finalisation et risques de reprise, sans comptage global
pénalisant les seules phases futures. Ils MUST considérer déblocage prouvé,
progression vérifiable, effort et incertitude documentés sans score inventé
ni substitution de cible.

#### Scenario: Trois dépendances futures contre un blocage actuel
- **WHEN** A permet du code local utile avec trois dépendances d'intégration différées et B ne permet aucun développement à cause d'un prérequis actuel inaccessible
- **THEN** pour un mandat de développement compatible la sélection préfère A sans prétendre sa finalisation disponible.

#### Scenario: Cible imposée bloquée
- **WHEN** une cible explicite reste empêchée après examen de ses parties utiles
- **THEN** le classement ne permet ni substitution silencieuse ni duplication.

### Requirement: Contrat utilisable et relation sans prérequis courant

Les onze prompts MUST sourcer le contrat validé et les formats, comportements,
erreurs et invariants nécessaires aux critères locaux. Un mock MUST NOT
prouver le contrat. Un comportement essentiel indécis MUST rester à investiguer.
Une relation sans critère consommateur courant MUST être signalée sans prérequis
pour ce périmètre, sans obligation future inventée, effacement historique ou
quatrième qualification.

#### Scenario: Mock disponible sans contrat adopté
- **WHEN** un mock existe mais que le comportement métier nécessaire n'est pas validé
- **THEN** le mock ne suffit pas à établir la réalisabilité de l'opération dépendante.

#### Scenario: Optimisation future hors critères
- **WHEN** une relation concerne uniquement une optimisation éventuelle hors du périmètre validé
- **THEN** elle est signalée sans prérequis pour ce périmètre et ne devient pas une attente obligatoire de finalisation.

#### Scenario: Contrat partiel suffisant
- **WHEN** le contrat adopté couvre tous les comportements d'une unité locale mais pas une extension hors périmètre
- **THEN** cette extension ne bloque pas l'unité locale et les preuves restent limitées à ses critères.

### Requirement: Décisions terminales ACSP héritées du parent

ACSP MUST identifier son parent et transmettre le bilan sans imposer pause,
arrêt, clôture ou libération. CISMP/ISMP MUST conserver le choix explicite
pause/arrêt après épuisement. SCMP MUST traiter les dépendances et soumettre
les extensions selon SCM sans clôture automatique pour leur seule absence.
Un parent inconnu MUST entraîner une clarification de la décision concernée.

#### Scenario: CISMP sans décision terminale
- **WHEN** aucune unité ne peut avancer sous CISMP et que le choix pause/arrêt manque
- **THEN** ACSP transmet son bilan et ne fait pas clôturer le RUN automatiquement.

#### Scenario: SCMP avec prérequis traitable
- **WHEN** une dépendance interne autorisée reste réalisable sous SCMP
- **THEN** le codeur la traite sous mandat et ne demande pas une clôture automatique.

#### Scenario: Parent inconnu
- **WHEN** ACSP ne peut déterminer son parent au moment de conclure le blocage
- **THEN** il conserve les preuves et demande la décision applicable sans présumer arrêt ou permission.

## MODIFIED Requirements

### Requirement: Nécessité appréciée par opération dans cinq prompts

CISM/CISMP, ISM/ISMP et leur codeur ACSP MUST qualifier les dépendances par
opération/phase avant exclusion, exécution ou blocage : `OBLIGATOIRE MAINTENANT`,
`DIFFÉRABLE` ou `À DÉTERMINER`, séparément de leur satisfaction.
Sous SCMP, ACSP MUST utiliser l'analyse et la terminologie de SCM.
Les autres prompts autonomes MUST NOT importer cette classification.
Chaque processus MUST conserver sélection, autorisations et décisions terminales.

#### Scenario: Même dépendance et deux phases
- **WHEN** le contrat API permet le code local mais que l'intégration exige le service réel absent
- **THEN** la dépendance peut être différable pour le code local et obligatoire maintenant pour l'intégration
- **AND** son état de disponibilité reste inchangé dans les deux décisions.

#### Scenario: Application hors périmètre
- **WHEN** la méthode commune est consultée pendant SCM ou SCMP
- **THEN** elle n'importe pas les trois qualifications ni les décisions terminales des autres processus.

#### Scenario: Codeur ACSP sous SCMP
- **WHEN** SCMP utilise ACSP pour son codeur
- **THEN** le codeur documente les prérequis et phases dans le contrat du parent sans modifier les obligations de classification de SCMP.
