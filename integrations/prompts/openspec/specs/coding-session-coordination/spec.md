# coding-session-coordination Specification

## Purpose
Définir le traitement des dépendances des sessions de codage et les décisions
du développeur applicables selon le type de mandat, en préservant les preuves.

## Requirements

### Requirement: Décision explicite lors d'un blocage

Les sessions SCM et SCMP MUST traiter les dépendances nécessaires à leur mandat
dans le périmètre autorisé et MUST proposer au développeur toute extension ou
spécification nécessaire hors périmètre, avant de poursuivre après validation.
Les sessions CISM, CISMP, ISM et ISMP MUST demander le choix explicite entre
pause et arrêt lorsque leurs unités indépendantes autorisées sont épuisées.
Les changes incomplets MUST rester ouverts et leurs preuves MUST être préservées.

#### Scenario: Dépendance traitable dans SCM

- **WHEN** une dépendance nécessaire relève du périmètre autorisé de SCM ou SCMP
- **THEN** la session la réalise et la valide avant de poursuivre son mandat.

#### Scenario: Extension nécessaire dans SCM

- **WHEN** une dépendance nécessite une extension ou un change OpenSpec supplémentaire
- **THEN** la session propose le périmètre et les spécifications au développeur
- **AND** elle attend sa validation explicite avant les écritures correspondantes.

#### Scenario: Pause validée

- **WHEN** le développeur choisit la pause d'une session CISM, CISMP, ISM ou ISMP bloquée
- **THEN** cette session applique une pause sûre selon son protocole sans clôturer son RUN.

#### Scenario: Arrêt validé

- **WHEN** le développeur choisit l'arrêt d'une session CISM, CISMP, ISM ou ISMP bloquée
- **THEN** cette session enregistre le blocage et désarme son RUN lorsqu'il existe.

#### Scenario: Décision absente

- **WHEN** aucune décision explicite n'a été reçue pour une session CISM, CISMP, ISM ou ISMP bloquée
- **THEN** la session ne choisit ni la pause ni l'arrêt à la place du développeur.

#### Scenario: Dépendance impossible ou autorisation refusée

- **WHEN** une dépendance ne peut être traitée ou son autorisation est refusée
- **THEN** la session rapporte l'obstacle et préserve les preuves sans déclarer le mandat terminé.

#### Scenario: Fournisseur absent avec réalisation locale possible

- **WHEN** une brique d’intégration manque mais que le contrat validé permet encore du code ou des tests utiles dans le change adopté
- **THEN** la session réalise et vérifie toutes ces unités avant une demande d’interruption pour dépendance
- **AND** les preuves d’intégration et tâches globales non satisfaites restent ouvertes.

#### Scenario: Banc local empêché et LXC autorisé

- **WHEN** le banc local échoue et que DEVOPS autorise un banc LXC pertinent et sa préparation pour les tests
- **THEN** la session examine et utilise cette voie dans les autorisations applicables sans étendre une restriction propre au banc local
- **AND** elle distingue la preuve LXC de la qualification du profil final.

#### Scenario: Justification insuffisante d’arrêt

- **WHEN** un compte rendu invoque seulement une dépendance déclarée, un mandat terminé ou l’impossibilité d’archiver
- **THEN** l’orchestrateur refuse ce motif d’interruption et fait réaliser les unités accessibles ou compléter les preuves d’impossibilité.

### Requirement: Sélection d’une unité réellement développable

CISM et CISMP MUST identifier avant sélection tâches ou parties utiles, livrable,
fichiers, critères locaux, contrôles exécutables et prérequis de ces opérations.
Ils MUST privilégier le code utile et les prérequis débloquants réalisables avant
un audit isolé. Ils MUST distinguer réalisation locale, conception à proposer,
décision développeur et intégration différée ; une réalisation locale et une
intégration indisponible MAY coexister pour une même tâche.

#### Scenario: Audit disponible et code réalisable ailleurs
- **WHEN** un candidat ne permet qu’un audit et un autre offre une unité de code réalisable compatible avec le mandat
- **THEN** la sélection privilégie l’unité de code et explique son périmètre et ses contrôles.

#### Scenario: Aucun développement établi
- **WHEN** seul un travail préparatoire est établi après examen ciblé des candidats pertinents
- **THEN** la session l’annonce explicitement et identifie les décisions ou prérequis empêchant le développement sans présenter l’audit comme une réalisation.

#### Scenario: Partie locale utile avant intégration
- **WHEN** une tâche exige une intégration future mais possède une partie locale utile sur contrat validé dont les prérequis sont établis
- **THEN** cette partie est admissible pour un mandat de développement sans exiger la disponibilité finale du fournisseur.

#### Scenario: Unité trouvée avant la fin du catalogue

- **WHEN** une unité utile admissible satisfait les priorités impératives alors que d’autres changes restent non détaillés
- **THEN** la session sélectionne ou soumet le candidat selon son autorité puis réalise l’unité sans poursuivre une comparaison globale.

#### Scenario: Aucun candidat établi après un premier examen

- **WHEN** les premiers candidats ne permettent aucune unité accessible
- **THEN** la recherche est élargie progressivement et les motifs sourcés sont conservés sans supposer tous les autres changes bloqués.

### Requirement: Autonomie technique dans le change validé

Dans le périmètre validé, l’agent direct ou l’orchestrateur en pilotage MUST décider des détails techniques internes compatibles avec les contrats adoptés et réaliser les dépendances internes autorisées. Il MUST proposer une solution concrète aux décisions réservées au développeur. Il MUST NOT adopter une exigence nouvelle, étendre le périmètre, allouer des ressources supplémentaires ou contourner une permission sous cette autonomie.

#### Scenario: Choix interne

- **WHEN** plusieurs structures internes conformes satisfont les mêmes critères sans changer de contrat public
- **THEN** l’agent compétent choisit, justifie et teste sans nouvelle validation métier ; les validations de mandats pilotés restent requises.

#### Scenario: Arbitrage métier nécessaire

- **WHEN** un choix change le comportement métier ou une exigence validée
- **THEN** la session présente les options et une recommandation puis attend la validation applicable pour cette seule opération.

### Requirement: Coordination fondée sur la réservation effective

Les sessions MUST vérifier propriétaire, projet, unité, fichiers, ressources et portée actuelle des réservations avant de conclure à un conflit. Un chat ouvert, un titre, un état SGS ou une pause MUST NOT constituer à lui seul une réservation de tout un change. Une réservation exclusive existante MUST rester protégée jusqu’à libération ou accord autorisé.

#### Scenario: Chat ouvert sans réservation établie

- **WHEN** un autre chat porte le code du change sans réservation vérifiable
- **THEN** la session vérifie le travail effectif et organise l’exclusivité d’écriture sans exclure automatiquement le change ni présumer sa disponibilité.

#### Scenario: Réservation exclusive

- **WHEN** CAB réserve le change entier à un autre RUN
- **THEN** la session coordonne avec son propriétaire ou choisit une autre unité admissible sans contourner la réservation.

### Requirement: Avis de dépendance et capacités disponibles

CISM et CISMP MUST utiliser seulement les interfaces de coordination disponibles et autorisées du contrat installé, sans bloquer le travail indépendant en cas d’indisponibilité. Les déclarations MUST identifier projet, session, RUN, change, tâche ou capacité et critère ; les avis MUST référencer une preuve datée et sa portée. Le destinataire MUST revalider ses critères, distinguer livraison et traitement, et préserver une pause explicite.

#### Scenario: Avis reçu

- **WHEN** un avis annonce une tâche ou capacité validée
- **THEN** la session active réévalue ses propres critères aux frontières de travail et ne déduit ni permission ni reprise d’une pause.

#### Scenario: Brique non activée

- **WHEN** la boîte de coordination n’est pas disponible ou qualifiée sur le runtime installé
- **THEN** la session signale la limite, conserve les références utiles dans le suivi autorisé et poursuit les unités indépendantes sans installation implicite.

#### Scenario: Prérequis dans un autre change

- **WHEN** un prérequis est réalisable dans un change distinct
- **THEN** avant sélection il est examiné comme candidat débloquant ; après sélection la session coordonne ou soumet une extension sans abandonner silencieusement la cible unique.

### Requirement: Blocage limité aux opérations consommatrices

SCM/SCMP, CISM/CISMP, ISM/ISMP, SPCM/SPCMP, ACSP, ACL et RDB MUST qualifier
les dépendances par tâche ou partie utile, opération et phase (conception,
réalisation, tests locaux, intégration, validation finale), avec élément requis,
condition et preuves. Ils MUST NOT déduire un blocage global du seul état du
fournisseur ou d'une relation entre changes. Une inconnue MUST rester locale
aux opérations concernées ; les droits propres à chaque prompt MUST être préservés.

#### Scenario: Fournisseur ouvert et contrat utilisable
- **WHEN** le change fournisseur reste ouvert mais que le contrat nécessaire à la réalisation locale est validé et utilisable
- **THEN** la sélection et la réalisation autorisées peuvent avancer sur les opérations dont les prérequis sont établis
- **AND** les opérations exigeant le fournisseur réel restent en attente.

#### Scenario: Dépendance transitive sans effet local
- **WHEN** une chaîne de changes mentionne une dépendance dont aucun élément n'est requis par l'opération envisagée
- **THEN** cette chaîne seule ne bloque pas cette opération.

#### Scenario: Condition essentielle inconnue
- **WHEN** une condition essentielle à une opération ne peut pas être vérifiée
- **THEN** cette opération reste non vérifiable et les autres opérations autorisées dont les prérequis sont établis peuvent avancer.

### Requirement: Développement local sur contrat validé

Dans un mandat autorisé, la session MUST poursuivre code et tests locaux utiles
sur interfaces, schémas et comportements validés, avec ressources disponibles,
même si l'intégration attend le fournisseur réel. Elle MAY utiliser doubles
ou fixtures conformes aux seuls contrôles locaux qui le permettent. Elle MUST
NOT inventer un contrat métier, remplacer un propriétaire requis, contourner
la production ou simuler une permission. Les preuves MUST distinguer les phases.

#### Scenario: Client API avant disponibilité du service
- **WHEN** un contrat API validé définit les entrées, sorties et erreurs et que le service réel est indisponible
- **THEN** le client et ses contrôles locaux conformes peuvent être réalisés avec des doubles
- **AND** les contrôles d'intégration réels restent non exécutés ou indisponibles.

#### Scenario: Contrat public à inventer
- **WHEN** coder exige de choisir un comportement métier ou un schéma public non validé
- **THEN** la session propose la décision nécessaire et attend sa validation pour cette opération sans fabriquer de contrat.

#### Scenario: Permission ou réservation absente
- **WHEN** une opération nécessite une permission non accordée ou une ressource exclusivement réservée
- **THEN** un double de test ne lève pas cette barrière et seuls les autres travaux autorisés peuvent avancer.

### Requirement: Démonstration avant blocage global et preuves partielles

Avant exclusion, blocage global, pause ou arrêt pour dépendance, la session MUST
examiner tâches restantes, parties utiles, prérequis internes autorisés et
contrôles locaux. Elle MUST justifier qu'aucune opération utile ne peut avancer ;
une investigation incomplète MUST rester non vérifiable. ACL et RDB MUST
réévaluer l'effet du blocage même si la dépendance reste non satisfaite.
Les décisions terminales propres au prompt MUST rester applicables.

#### Scenario: Tâche incluant réalisation et intégration
- **WHEN** la partie locale est réalisée et testée mais que les critères de la tâche incluent une intégration indisponible
- **THEN** la réalisation partielle et ses preuves sont conservées et la tâche reste ouverte sans arrêt des autres opérations réalisables.

#### Scenario: Reprise sans changement du fournisseur
- **WHEN** un bilan historique invoque un fournisseur absent mais qu'une partie locale sur contrat validé est désormais établie réalisable
- **THEN** RDB et ACL peuvent qualifier le change partiellement réalisable sans déclarer la dépendance satisfaite ni lancer une reprise.

#### Scenario: Aucun travail utile restant
- **WHEN** toutes les parties utiles et tous les prérequis internes autorisés ont été examinés et qu'aucune opération restante ne peut avancer
- **THEN** la session documente les preuves par opération et applique la décision de blocage, pause ou arrêt prévue par son propre contrat sans déclarer une réussite globale.

### Requirement: Critères et droits préservés lors du découpage

La session MUST conserver les identifiants, critères et preuves des tâches.
Une partie réalisée MUST NOT suffire à cocher une tâche globale incomplète.
Tout amendement OpenSpec MUST respecter les autorisations applicables sans
réduire les exigences. Les bilans MUST distinguer réalisé et testé localement,
intégration en attente et validation finale en attente, avec solutions examinées.
Une analyse ACL, RDB ou SPCM MUST NOT autoriser une implémentation.

#### Scenario: Découpage nécessitant un amendement OpenSpec
- **WHEN** la partie réalisable demande de modifier une tâche ou une spécification
- **THEN** l'amendement attend l'autorisation applicable et conserve les exigences, identifiants et preuves historiques.

#### Scenario: Diagnostic sans droit d'écriture
- **WHEN** RDB identifie une réalisation locale possible
- **THEN** il restitue la proposition et ses conditions sans écrire ni lancer de session.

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

### Requirement: Discernement technique sourcé et limites d'autorité

Les cinq prompts MUST établir le besoin concret, le critère consommateur,
les contrats validés, les contrôles locaux possibles et les risques de reprise.
Leur justification MUST être synthétique et sourcée, sans score arbitraire.
Ils MUST NOT déduire l'obligation de la seule relation entre changes, ni
écarter une obligation explicite, inventer un contrat métier, simuler une
permission ou contourner une réservation. Un risque irréversible non autorisé
MUST suspendre l'opération concernée.

#### Scenario: Relation générique entre changes
- **WHEN** une dépendance est déclarée sans qu'une consommation actuelle soit démontrée
- **THEN** la session examine contrats, code et critères avant de conclure ; la relation seule ne suffit pas à bloquer ou à autoriser.

#### Scenario: Obligation explicite avant codage
- **WHEN** une exigence validée impose de satisfaire le prérequis avant la réalisation envisagée
- **THEN** la session le classe obligatoire maintenant et ne le rend pas différable par commodité.

#### Scenario: Permission ou réservation non accordée
- **WHEN** l'opération nécessite une permission manquante ou une ressource exclusivement réservée
- **THEN** la classification n'autorise ni cette opération ni un substitut contournant sa barrière.

#### Scenario: Risque de reprise irréversible
- **WHEN** développer sans le prérequis entraînerait un effet irréversible ou un risque non couvert par le mandat
- **THEN** la session suspend cette opération et propose la décision nécessaire, en préservant les autres travaux autorisés.

### Requirement: Conduite adaptée à la qualification

Pour une dépendance obligatoire maintenant non satisfaite, la session MUST
reporter les seules opérations concernées. Pour une dépendance différable,
elle MUST poursuivre le travail utile et vérifiable dans le périmètre autorisé,
avec contrats établis et risques de reprise limités et réversibles. Si la
nécessité est à déterminer, elle MUST mener une investigation ciblée et ne
présumer ni satisfaction ni autorisation. Les autres travaux autorisés MUST
pouvoir avancer.

#### Scenario: Service absent et tests locaux pertinents
- **WHEN** interfaces, données et comportements validés permettent du code utile et des tests locaux conformes sans service réel
- **THEN** la session peut classer le service différable pour ces opérations et les réaliser
- **AND** les contrôles exigeant le service réel restent en attente, sans déclarer l'intégration réussie.

#### Scenario: Donnée essentielle indisponible
- **WHEN** une opération exige une donnée effective manquante et qu'aucun travail utile conforme ne peut la précéder
- **THEN** elle reste empêchée par une dépendance obligatoire maintenant et les autres opérations sont examinées séparément.

#### Scenario: Contrat incertain
- **WHEN** les sources ne permettent pas de déterminer le comportement requis ou sont contradictoires
- **THEN** la qualification reste à déterminer, avec vérification ciblée ou décision à obtenir avant l'opération concernée, sans inventer le contrat.

### Requirement: Décision traçable et réévaluation aux frontières utiles

La session MUST consigner cible, opération/phase, dépendance et état observé,
qualification, justification, sources datées, travail permis, contrôles différés,
risques et condition de réexamen dans un suivi déjà autorisé. Elle MUST réévaluer
avant consommation réelle, à la reprise et après changement de contrat, preuve
ou périmètre. Elle MUST conserver l'historique et MUST NOT transformer un report
local en suppression définitive du prérequis ou en attente automatique.

#### Scenario: Passage du code local à l'intégration
- **WHEN** la session atteint l'intégration qui consomme une dépendance précédemment différée
- **THEN** elle requalifie le besoin et vérifie sa satisfaction avant cette opération, sans réutiliser le report comme permission.

#### Scenario: Nouvelle preuve ou reprise
- **WHEN** une preuve invalide le contrat retenu, le périmètre change ou la session reprend
- **THEN** les décisions affectées sont réévaluées avec leur historique sans invalider arbitrairement les autres preuves.

### Requirement: Autorité direct et piloté préservée

En CISM/ISM directs, l'agent MUST apprécier la nécessité dans son mandat.
En CISMP/ISMP, l'orchestrateur MUST valider la qualification sur les preuves
du codeur avant les mandats concernés ; ACSP MUST lui proposer la décision
sans s'accorder de droit supplémentaire. Les décisions réservées MUST rester
au développeur. CISM/CISMP MUST conserver ce contrat dans leurs sous-jobs
autorisés sans l'étendre aux invocations autonomes des autres prompts.

#### Scenario: Proposition du codeur piloté
- **WHEN** ACSP identifie une dépendance technique susceptible d'être différée
- **THEN** il présente justification, risques et contrôles à l'orchestrateur et attend l'autorisation du mandat correspondant avant d'agir.

#### Scenario: Sous-job de sélection dans un cycle
- **WHEN** CISM ou CISMP exécute son sous-job de sélection ou d'implémentation
- **THEN** la classification accompagne ses décisions dans le périmètre du cycle sans déclencher une autre session ni modifier le contrat d'un prompt autonome.

### Requirement: Preuves et critères globaux conservés

La session MUST distinguer réalisation locale, contrôles exécutés et validations
différées. Elle MUST NOT cocher une tâche ou archiver un change dont les critères
restent incomplets. Avant blocage global pour dépendance, elle MUST examiner
les opérations et parties utiles restantes et justifier leur empêchement.
Les choix pause/arrêt et autres conditions terminales propres aux cinq prompts
MUST rester applicables après épuisement du travail autorisé.

#### Scenario: Partie locale achevée et intégration en attente
- **WHEN** une tâche globale exige l'intégration et que seuls le code et les tests locaux sont réalisés
- **THEN** la session conserve ces preuves et laisse la tâche globale ouverte sans déclarer l'intégration validée.

#### Scenario: Aucun travail utile restant
- **WHEN** toutes les opérations utiles restantes sont empêchées par des besoins obligatoires non satisfaits ou des décisions indispensables non obtenues
- **THEN** la session justifie les empêchements et applique sa procédure terminale sans inventer une réussite ni une obligation de surveillance.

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

### Requirement: Contrat de coordination commun aux sept prompts
SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP SHALL référencer `SESSION_COORDINATION.md` depuis le référentiel résolu par DEVOPS.md. Cette référence SHALL être non exécutable et SHALL définir les responsabilités et frontières métier sans copier les commandes du transport ni étendre les autorisations du mandat.

#### Scenario: Chargement du contrat commun
- **WHEN** l'un des sept prompts est exécuté
- **THEN** son agent charge la référence commune et applique les seules obligations compatibles avec son rôle et son mandat

### Requirement: Responsabilité et boucle de coordination
L’agent direct et le codeur piloté autonome SHALL déclarer, publier, consulter,
vérifier et acquitter les avis dans leur mandat sans validation intermédiaire.
Les profils historiques SHALL conserver leur propriétaire jusqu’au transfert explicite.
Les consultations SHALL suivre les frontières actives du contrat commun ; un avis
SHALL NOT valider seul un critère ni lever une pause. Le parent SHALL conserver
les exceptions au cadrage et la revue finale.

#### Scenario: Réception puis revalidation
- **WHEN** un avis est consulté à une frontière active
- **THEN** le codeur vérifie la preuve et ses propres critères avant acquittement

#### Scenario: Capacité indisponible
- **WHEN** une capacité accessoire est indisponible alors que le rattachement CAB obligatoire fonctionne
- **THEN** le codeur signale la limite et poursuit les seules unités indépendantes autorisées ; une capacité CAB essentielle manquante suit l’exception de prévol

#### Scenario: Politique du parent
- **WHEN** une dépendance exige un arbitrage dépassant le cadrage autonome
- **THEN** le parent applique la politique de son mandat sans transformer les échanges courants en validations unitaires

### Requirement: Sélection progressive et passage à la réalisation

CISM/CISMP MUST commencer par un inventaire léger et des lectures progressives.
Dès qu’une unité admissible respecte les priorités impératives, ils MUST passer
aux étapes autorisées de réalisation sans recherche du meilleur candidat global.
L’examen exhaustif MUST servir seulement à justifier l’absence totale de candidat.
Les validations de sélection des autres prompts MUST rester applicables.

#### Scenario: Première unité accessible
- **WHEN** une unité est admissible et compatible avec les priorités impératives
- **THEN** le processus sélectionne ou soumet son périmètre selon son autorité sans détailler le reste du catalogue.

### Requirement: Réutilisation des contrats et preuves de sélection

Les sessions MUST réutiliser les références et preuves encore valides. Une
relecture complète MUST être justifiée par un chargement exigé, une modification,
une invalidation ou une perte de contexte. Les mandats autonomes MUST rester
complets et compacts, sans validation intermédiaire ; les RUN historiques MUST
garder leur profil. Les permissions et contrôles natifs MUST être préservés ;
aucun gain de coût ou de cache MUST être annoncé sans mesure.

#### Scenario: Reprise avec preuves valides
- **WHEN** les preuves déterminantes et les contrats restent valides et accessibles
- **THEN** la session réutilise leurs références et ne recommence pas l’analyse complète des changes.

### Requirement: Poursuite de toutes les unités accessibles

CISM/CISMP et ISM/ISMP MUST réaliser et vérifier toutes les unités utiles
accessibles du change adopté, même si une autre brique manque, sur contrat
validé et avec doubles conformes si adaptés. Ils MUST NOT interrompre le change
pour la seule indisponibilité d’intégration ou d’archivage, ni pour la fin d’un
mandat. Ils MUST examiner les bancs pertinents déjà autorisés, avec préparation
permise, en distinguant leurs preuves de la qualification finale.

#### Scenario: Partie locale avant fournisseur réel
- **WHEN** le fournisseur est absent mais que le contrat permet encore du code et des tests locaux utiles
- **THEN** la session réalise ces unités et conserve les critères globaux incomplets ouverts.

### Requirement: Bilan argumenté avant interruption pour dépendance

Avant une demande de pause ou d’arrêt pour dépendance, la session MUST présenter
au développeur réalisé, preuves, opérations et critères empêchés, brique requise,
impossibilité actuelle, alternatives essayées et résultats, absence d’autre
unité accessible, recommandation et reprise. L’orchestrateur MUST faire
poursuivre toute voie autorisée restante. Le choix explicite du développeur MUST
précéder la pause ou l’arrêt pour dépendance.

#### Scenario: Motif d’interruption insuffisant
- **WHEN** le bilan ne prouve pas l’épuisement des unités et alternatives autorisées
- **THEN** l’orchestrateur demande la poursuite ou les vérifications manquantes sans accepter une interruption pour ce seul motif.

### Requirement: Causes d’interruption distinctes et protections conservées

Les sessions MUST conserver les protections applicables à un arrêt explicite,
une échéance, une permission refusée, un effet incertain ou un risque hors mandat.
Elles MUST indiquer la cause réelle et sa source sans inventer une dépendance
métier. L’obligation de poursuivre MUST NOT lever une pause existante, étendre
un périmètre, contourner une réservation ou permettre un archivage incomplet.

#### Scenario: Permission refusée
- **WHEN** une opération est refusée par la politique native
- **THEN** la session préserve cette protection et rapporte le refus sans l’attribuer à une brique métier absente.

### Requirement: Codeur propriétaire sous mandat autonome
Les prompts pilotés MUST déléguer au codeur les déclarations, publications, réceptions
et acquittements de coordination courante lorsque le protocole qualifié le permet.
Le parent MUST intervenir uniquement pour les exceptions au cadrage et la revue finale.
Les profils historiques MUST rester explicitement distincts, sans double propriétaire.

#### Scenario: Avis de dépendance courant
- **WHEN** un codeur autonome produit une preuve dans son périmètre
- **THEN** il la publie sans validation intermédiaire du parent
