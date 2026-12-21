# Reprise de la publication Git

## Purpose

Vérifier le contrat dès le cadrage d’une publication Git et permettre la
reprise d’un refus certain en préservant les preuves du RUN.

## Requirements

### Requirement: Cadrage de la publication Git

CAB MUST exiger un contrat de type livraison lorsqu’un RUN porte GIT ou GITF.

#### Scenario: Contrat incompatible

- **WHEN** la création d’un RUN associe GIT ou GITF à un contrat autre que livraison
- **THEN** CAB MUST refuser l’ouverture du RUN.

### Requirement: Reprise d’un refus de contrat avant publication Git

CAB MUST permettre à l’administrateur local de corriger la nature d’un RUN
direct archivé et refusé avant livraison, sur preuve du refus et après
validation de la révision figée, de l’archive et de l’index isolé.

#### Scenario: Refus certain

- **WHEN** CAB vérifie le refus terminal lié au contrat et l’absence de livraison ou d’effet Git non résolu
- **THEN** CAB MUST corriger le type vers livraison, conserver le refus, les preuves, l’archive et l’index, puis attendre une demande distincte de publication.

#### Scenario: Effet incertain ou état divergent

- **WHEN** les preuves du refus manquent, un effet est indéterminé ou l’état vérifié a changé
- **THEN** CAB MUST refuser la reprise et préserver les données du RUN.

### Requirement: Worktree Git isolé par change

Pour un nouveau change sous GIT ou CICD sans mandat GITF ni CICDF, CAB MUST préparer un worktree enregistré et une branche privée avant les écritures. Il MUST lier le worktree au projet, au change, à son propriétaire, au commit de base et à la branche cible. Les preuves MUST identifier l’arborescence effectivement utilisée.

#### Scenario: Deux changes modifient le même chemin
- **WHEN** deux RUNs admissibles travaillent dans des worktrees distincts du dépôt commun
- **THEN** chaque écriture et chaque indexation portent sur la copie du change concerné
- **AND** les ressources réellement partagées restent soumises à leurs réservations

#### Scenario: Reprise du même change
- **WHEN** CAB vérifie le dépôt commun, le worktree, la base, les preuves et l’absence de propriétaire concurrent
- **THEN** il rattache le RUN autorisé au worktree existant sans remplacer les identifiants historiques

#### Scenario: Ajout tardif d’un mandat de publication
- **WHEN** un RUN a déjà écrit dans l’arborescence commune avant l’ajout de GIT ou de CICD
- **THEN** CAB présente les chemins, états, empreintes et preuves à transférer avant tout transfert approuvé

Pour les mandats GITF ou CICDF, CAB MUST exposer `worktree_required=false` et MUST dispenser le RUN de la préparation obligatoire d’un worktree. Cette règle MUST primer sur les mandats GIT et CICD et sur une exigence antérieure mémorisée. CAB MUST conserver le worktree déjà préparé et sa provenance jusqu’à sa restitution vérifiée. Le candidat de livraison intégrale et ses artefacts MUST rester isolés selon leur contrat de publication.

#### Scenario: Mandat intégral seul, mixte ou ajouté
- **WHEN** les mandats effectifs d’un RUN nouveau ou ouvert comprennent GITF ou CICDF
- **THEN** le prévol MUST accepter l’absence de worktree et le contexte Git MUST exposer `worktree_required=false`

#### Scenario: Mandat intégral ajouté à un RUN ayant un worktree
- **WHEN** un RUN avec un worktree déjà préparé reçoit GITF ou CICDF
- **THEN** CAB MUST appliquer la dispense et conserver la racine de travail et les preuves existantes

#### Scenario: Candidats CICDF depuis la racine partagée
- **WHEN** deux livraisons CICDF qualifiées du même projet partent de la racine partagée
- **THEN** CAB MUST isoler les candidats et leurs artefacts et coordonner les écritures partagées par leurs réservations existantes

### Requirement: Réconciliation des branches avant publication du change

CAB MUST préparer la réconciliation dans un candidat isolé à partir du travail qualifié et de la tête observée de la cible. Il MUST requalifier les preuves affectées et vérifier les références attendues avant publication. La branche de travail privée ne fait partie des références publiées que sur mandat explicite.

#### Scenario: La cible a avancé sans conflit de contenu
- **WHEN** les modifications du change et la tête observée se réconcilient de manière compatible
- **THEN** CAB prépare le candidat dans le mandat et n’admet la publication qu’après les contrôles affectés

#### Scenario: Conflit de contenu ou tête devenue obsolète
- **WHEN** un conflit demeure ou la cible avance après l’aperçu
- **THEN** CAB présente un nouvel aperçu de la réconciliation et exige l’approbation du diff exact en cas de conflit réel

#### Scenario: Copie principale contenant du travail local
- **WHEN** la mise à jour de la copie principale compromettrait ses fichiers ou son index local
- **THEN** CAB conserve le travail local et indique les chemins qui attendent une synchronisation

#### Scenario: Avance de la cible avant Vérifications
- **WHEN** la cible a avancé et le worktree porte des écritures en attente de qualification
- **THEN** CAB MUST préparer une fusion à trois voies dans des index temporaires et vérifier les préimages et la tête avant de l’appliquer
- **AND** CAB MUST conserver le RUN, rattacher les changements compatibles aux écritures constatées et qualifier la révision résultante
- **AND** un conflit réel MUST signaler les chemins concernés et conserver la base, l’index et les fichiers du worktree

#### Scenario: Résolution d’un conflit du même RUN
- **WHEN** le propriétaire propose une résolution des chemins en conflit après lecture de l’aperçu CAB
- **THEN** CAB MUST présenter le diff du résultat et l’empreinte de ses préimages
- **AND** CAB MUST appliquer uniquement le résultat revu et autorisé si la tête et les préimages concordent encore
- **AND** le RUN MUST garder son identité et reprendre ses vérifications

#### Scenario: Refus CICDF récupérable avant commit

- **WHEN** l’admission CICDF refuse un candidat avant l’émission d’un effet Git
- **THEN** CAB MUST exposer une prochaine action de reprise, d’attente ou d’arbitrage liée au RUN et à sa tentative
- **AND** CAB MUST réexaminer les préimages et la tête avant de permettre la reprise sur le même RUN
- **AND** une résolution assistée MUST présenter les chemins et les différences à arbitrer

#### Scenario: Attente de ressource ou effet indéterminé

- **WHEN** une réservation bloque la reprise ou un effet Git reste indéterminé
- **THEN** CAB MUST fournir la condition d’attente ou le reçu à réconcilier
- **AND** un effet indéterminé MUST rester protégé jusqu’à sa réconciliation

#### Scenario: Index privé déjà ouvert avant une reprise

- **WHEN** la cible a avancé et le même RUN possède un index privé ouvert sans livraison ni effet indéterminé
- **THEN** CAB MUST comparer l’arbre candidat de l’index, les écritures qualifiées du worktree et la tête cible dans un aperçu vérifiable
- **AND** CAB MUST préserver l’index et refuser une mutation si le contenu, les réservations ou les références divergent de cet aperçu
- **AND** CAB MUST rattacher à la nouvelle base le candidat et le RUN d’origine, après vérification des écritures et des références, et requalifier le contenu résultant

### Requirement: Couverture OpenSpec du candidat à publier

CAB MUST tracer les chemins et empreintes de l’archivage avant de publier le change. Il MUST vérifier la présence des pièces qualifiées de l’archive et des amendements documentaires du plan. Si une pièce manque à l’index, CAB MUST suspendre le commit et présenter le delta de reprise.

#### Scenario: Fichier d’archive qualifié absent de l’index candidat
- **WHEN** le commit est encore non émis et que CAB vérifie l’archive unique, la provenance, la réservation d’écriture et l’empreinte du fichier manquant
- **THEN** CAB peut ajouter uniquement ce fichier au candidat du même RUN et de la même livraison après aperçu et revérification
- **AND** CAB conserve le plan et le reçu antérieurs avec les preuves de l’extension

#### Scenario: Fichier sans preuve ou hors mandat
- **WHEN** la provenance, les empreintes ou le périmètre ne concordent pas
- **THEN** CAB laisse le commit en attente et signale les pièces à arbitrer

### Requirement: Reprise par forge sur le même reçu

CAB MUST vérifier les références attendues de chaque forge et corréler les preuves au commit de la livraison. Seul un envoi dont l’absence est établie MAY reprendre si ses préconditions sont conservées. Les références déjà confirmées restent la preuve de leur envoi initial.

#### Scenario: Une première forge a confirmé l’envoi
- **WHEN** une forge confirme l’envoi et qu’une autre n’a reçu aucun effet selon les preuves disponibles
- **THEN** CAB poursuit uniquement sur la forge restante avec le même commit, les mêmes références autorisées et le même reçu

#### Scenario: Référence distante divergente ou effet indéterminé
- **WHEN** la référence distante ne correspond plus à l’état attendu ou l’issue de l’envoi reste indéterminée
- **THEN** CAB conserve la protection, demande la preuve nécessaire et refuse l’envoi forcé

### Requirement: Restitution sûre du worktree d’un change

CAB MUST conserver le worktree privé et ses références tant qu’un travail à reprendre, une publication, une réconciliation ou un effet indéterminé subsiste. CAB MUST vérifier l’identité du worktree et la couverture de sa restitution avant de le retirer.

#### Scenario: Atelier de test nettoyé avant publication
- **WHEN** le passage Nettoyage retire l’atelier de test sous /tmp
- **THEN** le worktree du change reste disponible pour la réconciliation et la publication

#### Scenario: Clôture et restitution
- **WHEN** les résultats et la restitution sont prouvés pour le seul worktree concerné
- **THEN** CAB clôture et retire le worktree selon le profil applicable, avec un reçu et sans modifier les copies des autres changes

#### Scenario: Sources du RUN concordantes avant la Clôture

- **WHEN** la Publication d’un RUN GIT ou CICD est confirmée
- **THEN** CAB MUST vérifier avant la Clôture la concordance des chemins source attribués au RUN entre le commit attesté, l’index commun et la copie principale
- **AND** CAB MUST maintenir la reprise ouverte tant qu’un chemin source du RUN attend sa réconciliation
- **AND** les états des fichiers extra-RUN et les rapports produits par CAB à la Clôture MUST rester préservés

#### Scenario: Report en attente après confirmation des forges

- **WHEN** une livraison confirmée possède un report incomplet ou dont la preuve doit être actualisée
- **THEN** CAB MUST exposer les préimages, les chemins concernés et le parcours de reprise sur le même reçu
- **AND** CAB MUST reprendre le seul report admissible, sans rejouer le commit, la publication ou la construction des artefacts

### Requirement: Candidat intégral figé par livraison

Avant la construction d’une livraison CICDF, CAB MUST figer l’inventaire admissible, ses provenances, la base Git, la version et la révision qualifiée. CAB MUST protéger l’appropriation de la version et de son tag et vérifier les références attendues avant promotion.

#### Scenario: La branche avance après qualification
- **WHEN** une autre livraison fait avancer la tête visée
- **THEN** CAB applique la reprise Git sur le même RUN et compare le contenu à publier au candidat qualifié
- **AND** CAB exige les contrôles affectés lorsqu’un contenu qualifié change.

#### Scenario: Divergence des sources avant commit CICDF

- **WHEN** le worktree principal, l’index commun ou le RUN présentent des entrées différentes pour un chemin admissible
- **THEN** CAB MUST distinguer la concordance qualifiée, le rapprochement compatible à requalifier et le conflit qui exige une décision
- **AND** CAB MUST fournir les chemins, les provenances et les entrées Git nécessaires à un aperçu vérifiable
- **AND** CAB MUST isoler le candidat et MUST NOT écraser les sources ni les index de travail

#### Scenario: Rapprochement déjà couvert ou nouvelle révision

- **WHEN** la comparaison prouve que le résultat correspond exactement à l’entrée qualifiée du RUN
- **THEN** CAB MAY continuer sur cette preuve en préservant les entrées partagées
- **AND** une proposition qui change le contenu qualifié MUST être revalidée avant la publication

### Requirement: Rapprochement propre de la base avant prévol

CAB MUST permettre l’avance de la base du worktree d’un RUN direct dès le
prévol lorsque la cible descend de la base, que l’arbre de travail et son
index sont propres, que l’index de session est absent ou admissible et
qu’aucun effet protégé n’est en cours. L’aperçu MUST identifier le worktree,
la branche privée, la base et la tête cible sans modifier le worktree.

#### Scenario: Avance autorisée sur aperçu vérifié

- **WHEN** l’autorité du RUN approuve l’aperçu courant d’une avance sans conflit
- **THEN** CAB MUST actualiser la branche privée et la base du même RUN, puis enregistrer le reçu
- **AND** un prévol TED refusé reste réexécutable selon ses gardes existantes

#### Scenario: Nouvelle modification ou cible divergente

- **WHEN** la tête, l’arbre ou l’index diverge de l’aperçu, ou que la cible ne descend plus de la base
- **THEN** CAB MUST refuser l’avance sans appliquer de résolution implicite
- **AND** le parcours de rapprochement avec conflits reste disponible pour les modifications admissibles

#### Scenario: Avance avec fichiers locaux admissibles

- **GIVEN** la branche cible descend de la base du RUN et des fichiers locaux existent dans son worktree
- **WHEN** la comparaison à trois voies sans conflit est approuvée avec son empreinte
- **THEN** CAB MUST appliquer le rapprochement vérifié, conserver les fichiers locaux et enregistrer l’avance sur le même RUN
- **AND** CAB MUST refuser l’application si l’aperçu devient obsolète.

### Requirement: Périmètre de la projection Git après commit

La projection du worktree MUST utiliser le filtre commun des rapports de statistiques et préserver les écritures hors périmètre de la livraison.

#### Scenario: Projection d’un commit qualifié avec des rapports préexistants

- **WHEN** CAB inspecte la projection du commit attesté avant les envois
- **THEN** il MUST distinguer la projection qualifiée des rapports et des écritures étrangères au change.

### Requirement: Base d’un index ouvert avant le premier commit

CAB MUST rapprocher l’index privé ouvert avant le premier commit à partir des preuves de création du commit, des arbres Git et des écritures qualifiées du RUN. Toute divergence non expliquée MUST bloquer l’application.

#### Scenario: Premier commit créé par CAB

- **WHEN** CAB crée le premier commit d’un dépôt dont un RUN actif possède déjà un index ouvert
- **THEN** CAB MUST pouvoir rattacher l’index admissible à ce commit en préservant les entrées qualifiées et les écritures concurrentes

#### Scenario: Index existant avec base vide

- **WHEN** un administrateur demande la reprise d’un index ouvert sans base après le premier commit CAB
- **THEN** CAB MUST présenter en lecture seule les empreintes du premier commit, de l’index privé, de sa référence de conservation, de l’index partagé et des fichiers qualifiés concernés
- **AND** CAB MUST expliquer les déplacements et suppressions prouvés par les écritures de l’archivage OpenSpec
- **AND** CAB MUST revérifier ces éléments sous les verrous CAB et Git avant de produire un nouvel index rattaché à sa base
- **AND** CAB MUST conserver l’index original et restituer un reçu durable pour la même demande

#### Scenario: État incompatible avec la reprise

- **WHEN** la tête, l’index, une preuve de fichier ou une référence distante ne concorde plus avec l’aperçu, ou qu’une livraison ou un effet non réconcilié existe
- **THEN** CAB MUST refuser l’application et conserver les index, les fichiers et les reçus observés

### Requirement: Reprise d’un index hérité avant publication

CAB MUST prouver l’identité du projet, du change, de la session native et de l’acteur ainsi que l’usage de l’index par le RUN qui reprend la publication.

#### Scenario: Le RUN successeur a utilisé l’index

- **WHEN** la clôture du RUN initial et un effet Git attestent la réutilisation de l’index par le RUN successeur
- **THEN** CAB MUST lier ces preuves à l’aperçu et les revérifier sous verrou à l’application

#### Scenario: Bilan archivé retiré avec entrée partagée résiduelle

- **WHEN** le bilan de clôture, le déplacement de l’archive et l’inventaire du Nettoyage prouvent le retrait du même blob
- **THEN** CAB MUST écarter le bilan du candidat privé et conserver les preuves de l’entrée partagée
- **AND** CAB MUST refuser l’application si l’empreinte, le retrait ou l’origine diverge

#### Scenario: Bail du changelog expiré avant réparation

- **WHEN** l’expiration cite l’ancien index et que la réparation préserve le changelog soumis et son entrée Git
- **THEN** CAB MUST rattacher une nouvelle preuve à la même tentative et conserver l’observation originale
- **AND** CAB MUST permettre la reprise de Publication sur le même RUN si les autres gardes restent satisfaites

### Requirement: Reprise de la réconciliation interrompue d’un index ouvert

Après une interruption d’une réconciliation locale d’index ouvert, CAB MUST enregistrer le succès sur preuve concordante avant d’autoriser de nouvelles écritures. La reprise MUST vérifier l’ancienne base, la nouvelle base, l’arbre candidat et sa présence dans l’index privé et le worktree, l’index ordinaire, ainsi que l’empreinte et la référence de sauvegarde. CAB MUST conserver le reçu incertain et la sauvegarde, sans rejouer les écritures Git.

#### Scenario: Effet Git déjà réalisé

- **GIVEN** la réconciliation a déplacé les références et remplacé l’index privé
- **WHEN** l’administrateur confirme l’aperçu avec son empreinte en cours de validité
- **THEN** CAB actualise les métadonnées du même RUN et du même index, consigne le reçu et exige une requalification
- **AND** une répétition de la même demande retourne le même reçu

#### Scenario: Effet incomplet ou divergent

- **WHEN** une preuve manque, une référence diverge ou des opérations concurrentes empêchent la vérification
- **THEN** CAB conserve le statut incertain et refuse la reprise

### Requirement: Publication avec retrait différé sur preuve locale

Après commit attesté, CAB MUST pouvoir différer le retrait d’un worktree retenu à cause d’un contenu local connu si le report du commit est observé sans divergence. CAB MUST poursuivre les seuls envois admissibles sur le même reçu et conserver la copie. CAB MUST conserver la protection si le report, les références ou un effet de retrait restent indéterminés.

#### Scenario: Contenu local conservé
- **WHEN** le commit est vérifié et le retrait est refusé pour contenu local
- **THEN** CAB atteste la conservation de la copie et poursuit les envois sur ce commit

#### Scenario: Projection ou retrait indéterminé
- **WHEN** la projection diverge ou le retrait reste indéterminé
- **THEN** CAB empêche la continuation qui dépend de cette preuve

### Requirement: Reprise automatique d’une projection locale versionnée attestée

Pour une livraison versionnée arrêtée après commit avant tout effet aval, CAB MUST reprendre le même reçu lorsque la projection locale concorde avec le commit et les préimages attestées. CAB MUST conserver une sauvegarde durable avant toute écriture et MUST NOT rejouer le commit ni un effet aval incertain.

#### Scenario: Projection prouvée après interruption
- **WHEN** les préimages, la fusion, le tag, l’index, les réservations et les étapes aval concordent
- **THEN** CAB MUST vérifier sous verrou chaque préimage enregistrée et une fusion à trois voies identique au blob publié
- **AND** CAB MUST reprendre uniquement la projection restante et les étapes aval vierges sur le reçu d’origine
- **AND** CAB MUST retrouver les sauvegardes déjà établies après une interruption.

#### Scenario: Projection non prouvée
- **WHEN** un fichier, une référence, une réservation ou un effet aval contredit la preuve attendue
- **THEN** CAB MUST préserver les contenus, maintenir la protection du reçu et exposer le motif disponible.

### Requirement: Preuves de restitution dans l’alignement manuel

L’alignement manuel MUST réutiliser les contrôles de retrait de la publication
et vérifier les preuves applicables à la session, à la branche, au worktree et
aux révisions constatées.

#### Scenario: Retrait vérifié sur preuve

- **WHEN** les commits sont intégrés et le reçu permet de prouver que le contenu de la copie est couvert
- **THEN** CAB MUST vérifier la disparition du chemin et du rattachement Git avant de supprimer la référence de session sous garde de révision
- **AND** CAB MUST constater le retrait par relecture.

#### Scenario: Reprise sans répétition des effets

- **WHEN** un reçu d’alignement reprend après décision ou interruption
- **THEN** CAB MUST revalider les identités et réconcilier les effets déjà exécutés avant de poursuivre
- **AND** CAB MUST conserver la protection d’un effet encore indéterminé.

#### Scenario: Preuves par chemin

- **WHEN** un worktree intégré comporte plusieurs écarts
- **THEN** CAB MUST vérifier séparément l’index, le contenu et le mode de chaque fichier concerné
- **AND** CAB MUST retirer la copie seulement lorsque les écarts sont couverts ou que leur résolution est vérifiée
- **AND** une preuve valable sur un chemin MUST rester exploitable lorsque d’autres chemins exigent une décision.

#### Scenario: Sauvegarde privée restaurable

- **WHEN** un retrait confirmé peut faire disparaître du contenu local ou des commits non fusionnés
- **THEN** CAB MUST mettre à l’abri les objets Git, l’index et le contenu local nécessaires à la restauration
- **AND** CAB MUST vérifier la reconstitution de la copie avant le retrait et conserver les preuves sur le même reçu.

#### Scenario: Retrait sans fusion

- **WHEN** l’administrateur confirme le retrait sans fusion après avoir vu les fichiers concernés
- **THEN** CAB MUST préserver la branche principale et retirer uniquement la copie et la référence confirmées, sur preuve de restauration.
- **AND** CAB MUST confirmer la disparition du dossier physique et du rattachement avant de conclure.

#### Scenario: Groupe POSIX par défaut du propriétaire

- **WHEN** le projet ne configure pas de groupe explicite
- **THEN** CAB MUST préparer le retrait avec les identités POSIX déjà résolues pour Git.

#### Scenario: Reprise sans fusion après une avance de la principale

- **WHEN** la même principale a avancé en conservant la tête approuvée entre la sauvegarde et la reprise sans fusion
- **THEN** CAB MUST réutiliser la sauvegarde vérifiée du même reçu et vérifier la référence et le contenu local avant retrait
- **AND** CAB MUST préserver la principale et suspendre le retrait en cas de réécriture de son historique.

#### Scenario: Purge ciblée après retrait vérifié

- **WHEN** la suppression sans fusion avec sauvegarde incluse est confirmée
- **THEN** CAB MUST vérifier la sauvegarde restaurable, retirer la branche locale et le dossier, puis vérifier leur disparition avant de purger uniquement la sauvegarde de ce reçu
- **AND** la clôture du reçu MUST conserver la preuve de retrait et confirmer l’absence de la sauvegarde.

#### Scenario: Purge interrompue

- **WHEN** le retrait est vérifié et que la purge est interrompue
- **THEN** CAB MUST reprendre uniquement la purge identifiée sur le même reçu
- **AND** CAB MUST refuser l’effacement d’une copie divergente et préserver toute autre sauvegarde ou copie restaurée.

### Requirement: Reprise administrative d’une release bloquée par le jalon automatique

CAB MUST permettre à un administrateur de prévisualiser en lecture seule puis de reprendre sur le même reçu une release CICDF dont la configuration a échoué avant inventaire, connexion et mutation si l’initialisation automatique de `PROJECT_STATE` est le seul écart attesté.

#### Scenario: Jalon automatique attesté et seul écart

- **GIVEN** la livraison a envoyé le commit et le tag, construit l’artefact et acquis les autres releases
- **AND** l’événement historique unique atteste l’initialisation automatique sur ce projet entre le gel de la configuration et l’échec
- **WHEN** l’inverse de la seule affectation canonique retrouve exactement le digest normalisé figé et sa réapplication reconstitue la configuration courante
- **AND** les identités d’artefact et de forge, les adresses de publication et les références distantes correspondent aux preuves figées
- **THEN** l’aperçu expose la preuve et l’empreinte attendue sans effet
- **AND** l’application vérifie cette empreinte sous verrou, consigne l’autorité, la justification et le `request_id`, et conserve le plan et le reçu d’échec
- **AND** CAB reprend uniquement la release concernée avec l’image, le commit et le tag existants puis poursuit les vérifications, la restitution et la clôture

#### Scenario: Preuve insuffisante ou effet protégé

- **WHEN** l’aperçu est obsolète, une autre dérive subsiste, le jalon est manuel ou non attesté, une identité diverge, la concurrence est inadmissible ou la release a émis un effet ou en porte un d’état `UNKNOWN`
- **THEN** CAB refuse la reprise et préserve le reçu et les protections

#### Scenario: Interruption ou réponse perdue

- **WHEN** un administrateur consulte la reprise avec le même `request_id` et la même intention
- **THEN** CAB restitue le même reçu sans nouvelle publication
- **AND** il refuse un changement d’intention sur cet identifiant et conserve la protection d’un effet indéterminé

### Requirement: Preuves d’une reprise native antérieure au jalon automatique

CAB MUST reconnaître un reçu CICDF ayant subi une reprise postcommit native lors de l’admission d’une reprise ciblée de release après initialisation automatique de `PROJECT_STATE`.

#### Scenario: Effet Git de reprise et marqueurs attestés

- **GIVEN** une intention native de reprise attestée pour le même projet, RUN, reçu et version
- **AND** l’effet Git `EFFECT-<intent_id>` est complet sur le même index et correspond au reçu du commit courant après retrait du seul marqueur `intent_id`
- **AND** les étapes de vérification et de retrait restent en attente avec au plus les deux marqueurs conservatoires de cette intention
- **AND** la release a échoué avant inventaire, connexion et émission avec au plus ces marqueurs en plus de son diagnostic de configuration
- **WHEN** la preuve du seul delta canonique de `PROJECT_STATE` et celles des références et artefacts sont concordantes
- **THEN** l’aperçu restitue l’empreinte attendue et l’application bornée reprend la seule release en échec sur le même reçu
- **AND** le plan, les effets Git antérieurs et la preuve de l’échec sont conservés

#### Scenario: Provenance divergente ou émission incertaine

- **WHEN** un marqueur est sans preuve, pointe vers une autre intention, un autre reçu ou un commit différent, ou révèle un effet déjà émis ou inconnu
- **THEN** CAB refuse la reprise et conserve les protections du reçu

### Requirement: Matérialisation du candidat de publication intégrale

Pour toute nouvelle publication CICDF ou GITF, CAB MUST créer un worktree de publication dédié au reçu et y matérialiser l’arbre issu de la capture intégrale admissible. CAB MUST attester le commit de base, l’arbre et la provenance des entrées capturées. La dispense de worktree de codage reste applicable.

#### Scenario: Capture de toutes les sources admissibles

- **WHEN** CAB prépare une nouvelle publication intégrale
- **THEN** CAB MUST intégrer les ajouts, modifications et suppressions admissibles de la copie de travail, de l’index commun et des index de session couverts par le mandat, quelle que soit leur origine
- **AND** CAB MUST vérifier la concordance du worktree et de son index avec les entrées Git de l’arbre attesté en préservant les copies et index sources pendant la préparation.

#### Scenario: Divergence des entrées

- **WHEN** les sources présentent plusieurs états d’un chemin admissible
- **THEN** CAB MUST appliquer les règles de rapprochement et de protection du candidat avant fusion
- **AND** CAB MUST suspendre la fusion et exposer la provenance des entrées lorsqu’une divergence reste à résoudre.

#### Scenario: Modification tardive des sources

- **WHEN** une source est modifiée après la capture
- **THEN** CAB MUST préserver la modification dans sa source et vérifier les protections d’actualisation avant fusion
- **AND** CAB MUST obtenir une nouvelle qualification avant d’inclure une modification de l’arbre attesté.

### Requirement: Reprise d’une livraison CICD interrompue après commit

CAB MUST admettre la reprise du même reçu CICD de portée change après un interblocage postcommit attesté et avant tout dispatch aval. CAB MUST réutiliser le commit et le tag attestés.

#### Scenario: Interblocage avant les envois

- **WHEN** le commit, le tag, l’index et la version projet concordent avec les preuves locales, que le worker a consigné un SQLSTATE 40P01 sur le même plan et qu’aucune étape aval ni réservation aval n’a été émise
- **THEN** CAB vérifie les références des forges et prépare la reprise sur le reçu d’origine
- **AND** un même identifiant de reprise retrouve le reçu existant sans rejouer le commit

#### Scenario: Prouver l’absence d’effet aval

- **WHEN** une référence a divergé, une réservation aval a existé ou les preuves d’interruption sont incomplètes
- **THEN** CAB refuse la reprise et conserve l’état précédemment attesté
