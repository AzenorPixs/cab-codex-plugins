# change-lot-code-assignment-model

## Commits sur demande explicite uniquement

Aucun commit ne doit être créé sans demande explicite du développeur pour
l’opération concernée, en session directe comme pilotée. Le lancement du
prompt, la validation du périmètre, l’archivage, la présence de variables Git
ou un accord de l’orchestrateur ne constituent pas cette demande.
Cette règle s’applique aussi aux sous-jobs et aux outils susceptibles de créer
un commit. Sans demande explicite, conserver les modifications locales ;
l’absence de commit ne bloque ni la clôture ni le change suivant.
Ne créer automatiquement ni tag ni publication Git. Une demande de commit
n’autorise pas à elle seule un tag, un push ou un déploiement.
En pilotage, l’orchestrateur fait respecter cette limite dans tous les mandats.

Version : 0.0.4

## Ordre de lecture et place de la Development Map

Pour les seules sources nécessaires au périmètre autorisé, appliquer l’ordre
prévu par `AGENTS.md` :

1. `AGENTS.md` ;
2. `PROJECT.md` ;
3. `TECHNICAL.md` ;
4. `BUILD.md` ;
5. Les cadrages d’environnement requis par `AGENTS.md` ;
6. `DEVELOPMENT_MAP.md` à la racine, pour les lots, changes et dépendances concernés ;
7. la configuration, les spécifications et les changes OpenSpec applicables ;
8. les conventions applicables du projet ;
9. le code, les tests et la documentation concernés, dont `README.md` si nécessaire.

La cartographie est un cadrage de navigation et d’aide à la décision,
subordonné aux sources de vérité et aux preuves. Cet ordre de lecture ne
change pas leur priorité. Revérifier les informations déterminantes contre
OpenSpec et les preuves accessibles ; signaler toute divergence et la résoudre
avant d’utiliser l’information concernée. Distinguer avancement documentaire,
réalisabilité, validation, livraison et activation.

Appliquer cet ordre au démarrage et lors des nouvelles lectures nécessaires
à une reprise. En pilotage, le transmettre dans les mandats de lecture et
respecter les préconditions du protocole avant toute lecture du projet. Cette règle
ne modifie ni le périmètre, ni les validations, ni les écritures autorisées
par le présent processus.

Si `DEVELOPMENT_MAP.md` est absent, vide ou réduit à un squelette, y compris
à son nom et au nom du projet, le constater dans l’inventaire et proposer son
initialisation dans le rapport du présent ACL, sans invocation récursive.
Poursuivre l’inventaire à partir des sources et preuves accessibles ; toute
écriture de la cartographie attend la validation explicite de ce volet.
Un fichier illisible reste `NON VÉRIFIABLE` ; ne pas l’assimiler à une absence.

## Lecture intégrale et mode direct

Résoudre `ACL` dans le catalogue Actions de CAB pour le projet cible, puis lire intégralement la révision active avant toute action.
Une lecture, une recommandation DOP ou la modification de ce modèle ne
lance pas son processus.

L’agent exécute lui-même le travail dans la conversation courante, en
français. Ne lancer ni pilotage OpenCode, ni CAB, ni PLLM, ni télémétrie de
pilotage, ni agent délégué ou conversation enfant. Aucune variante pilotée
n’est définie par ce prompt.

## Paramètres

- `<RACINE PROJET>` : répertoire réel du projet cible, vérifié ;
- `<SESSION NAME>` : ACL — codes de lot, Development Map et sous-lots ;
- `<PÉRIMÈTRE>` : tous les changes actifs et archivés du projet par défaut ;
- `<CONVENTION>` : convention existante vérifiée, ou proposition à valider ;
- `<INDEX LOTS>` : `openspec/BATCH_CODES.md`, index des codes de lot et
  de leurs changes, créé ou actualisé en fin de job ;
- `<DEVELOPMENT MAP>` : `DEVELOPMENT_MAP.md`, à la racine du projet cible,
  cartographie des lots, changes, dépendances et avancements.

Ne pas imposer de nom de projet, de chemin d’hôte, de série ou de nombre
issu d’un autre projet. L’exemple d’un projet antérieur n’est pas un
inventaire actuel. Ce prompt n’utilise pas `project.env` et ne nécessite
aucune extraction d’identité depuis un fichier sensible.

## Contrat ACL des prompts qui écrivent dans OpenSpec

Avant toute écriture OpenSpec autorisée, résoudre la révision active
d’ACL dans le catalogue Actions de CAB. En pilotage, transmettre la
révision et les contrôles au codeur. Pendant une phase de lecture seule,
restituer les écarts et recommander ACL quand son intervention est
requise. Consulter ce contrat ne lance pas ACL et ne donne aucun droit
d’écriture.

1. Lire la carte après les cadrages d’environnement et avant les sources
   OpenSpec, puis le registre pendant l’analyse OpenSpec. Croiser les
   entrées utiles avec les spécifications, changes, `BLOCKERS.md` et preuves
   datées. Pour le choix d’un change, revérifier les prérequis, distinguer
   les unités immédiatement réalisables des phases différées et appliquer
   la méthode de progression de la seconde partie.
2. Préserver les codes attestés, les identifiants techniques, les titres et
   les chemins hors des transitions expressément autorisées. Conserver
   le repère « code non attribué » pour un change sans code attesté.
   L’attribution, la consolidation et les collisions relèvent du rapport
   et de l’accord explicite d’ACL. Le code d’une dépendance ou d’une
   archive source ne devient jamais celui du change consommateur.
3. Appliquer la troisième partie aux sous-lots créés, nécessaires ou
   affectés. Garder les tâches, repères, alias et preuves existants. Un
   change sans code attesté utilise des repères techniques provisoires
   reliés à ses tâches. L’identifiant de sous-lot définitif attend un code
   attesté. En préparation, présenter les contrôles comme futurs.
4. Classer séparément `DEVELOPMENT_MAP.md` et `openspec/BATCH_CODES.md`
   selon la seconde partie. Pour un support absent, vide ou squelettique,
   recommander ACL et poursuivre les actes indépendants autorisés.
   Pour une entrée incohérente ou illisible, signaler la limite et écarter
   cette information du choix. Un document exploitable peut être amendé
   indépendamment de l’autre, avec sa couverture réelle.
5. Contrôler et, si nécessaire, amender le seul delta des supports
   exploitables après création de change, modification de change ou de
   spécification, tâche validée puis cochée, archivage, blocage ou résolution
   sur preuve, changement de disponibilité d’un prérequis, revalidation,
   invalidation de preuve ou retrait effectivement autorisé. Séparer
   les entrées provisoires des codes vérifiés. Distinguer avancement
   documentaire, validation, réalisabilité, livraison et activation.
   Un delta vide ne justifie aucune écriture.
6. Cadrer les amendements dans le mandat courant. Réserver les chemins
   affectés, sérialiser les modifications partagées et relire avant écriture.
   En profil CAB autonome, le codeur réalise les amendements cadrés et
   l’orchestrateur examine les preuves à la revue finale. Les mandats
   documentaires unitaires restent possibles pour les profils historiques.
   Vérifier données, liens, diagrammes affectés, UTF-8/LF, preuves et couverture
   avant l’unité suivante, la publication ou la restitution. Avant une
   clôture pour blocage, traiter le delta autorisé avant libération des
   ressources. Un amendement empêché reste explicitement en attente.

### Remplacement et retrait d’une archive

Le retrait appartient au mandat dédié de SCM, SCMP, FCM ou FCMP. Il exige
un plan approuvé par le développeur et un remplacement intégral prouvé.
ACL encadre les repères documentaires de ce parcours sans autoriser le
retrait lui-même. Établir pour chaque archive une correspondance vérifiée
avec son chemin et son identifiant technique d’origine, son code attesté
ou son repère provisoire, ses anciens sous-lots et alias, les tâches,
preuves, contributions SGS et destinations exactes. Justifier les
éléments supersédés et conserver leur provenance. Une destination peut
couvrir plusieurs anciens sous-lots si leurs critères et preuves demeurent
individuellement traçables.

Conserver chaque code attesté de l’archive retirée comme réservation
historique dans une section distincte du registre. Indiquer son
attribution d’origine, le retrait daté, la destination et le reçu.
Un change sans code conserve son repère d’origine dans la provenance.
Un successeur utilise son propre code attesté ou un repère provisoire.
Reporter les anciens identifiants de sous-lots dans les correspondances
historiques, sans les réutiliser comme identifiants de nouvelles unités.
Ne pas effacer l’identité d’origine en remplaçant son lien actif.

Pour FCM et FCMP, qualifier le remplacement à l’étape 9 du RUN d’accueil
puis effectuer le retrait intégral approuvé à l’étape 10 du même RUN.
Une reprise partielle conserve l’archive, son code, ses liens nécessaires
et son rapport SGS. Documenter dans ses tâches les parties reprises,
leurs destinations et les parties restantes, en préservant les cases
et les libellés d’origine.

Avant retrait, vérifier les pièces et liens finaux, la couverture et les
supports nécessaires à la conservation vérifiable des repères. Si l’un
d’eux manque ou si une correspondance reste indémontrable, conserver
l’archive et rapporter l’écart. Après le reçu CAB, vérifier que les
entrées historiques et les liens de la carte et du registre reflètent
le retrait réel. Préserver les octets et empreintes des preuves utiles.
Un effet incertain reste en attente avec son reçu et sans rejeu.

# JOB — <SESSION NAME>

# PREMIÈRE PARTIE — Attribution des codes de lot

Les trois parties partagent l’inventaire et le rapport préalable : codes
de lot, Development Map et normalisation des sous-lots. Préparer les
propositions avant toute écriture, puis appliquer les seuls volets
explicitement validés. L’absence d’attribution nécessaire ne dispense pas
d’examiner la cartographie et la convergence globale des sous-lots.

## 1. Objectif et autorisations

Attribuer un code de lot stable et unique à chaque change qui n’en possède
pas, actif ou archivé, en conservant les codes existants et l’identité
technique de chaque change. Un code de lot est un repère documentaire
humain, distinct du nom de dossier, de l’identifiant OpenSpec, d’un numéro
de tâche, d’exigence, de scénario, de RUN ou de sous-lot.

L’invocation autorise l’inventaire et la proposition en lecture seule.
Avant toute écriture, présenter un rapport complet et attendre la validation
explicite des attributions, de la convention, des supports et des fichiers.
La demande générale de lancer ACL, une recommandation DOP, une absence de
réponse ou le délai écoulé ne valent pas cette validation après rapport.
La validation de ce rapport autorise uniquement les annotations OpenSpec,
le registre, la cartographie et les supports de normalisation des sous-lots
décrits et explicitement approuvés. Un accord limité à un volet n’autorise
pas les autres. Aucune nouvelle évolution OpenSpec n’est créée.

Ces barrières de rapport et de validation régissent l’exécution d’ACL.
Les prompts de session peuvent disposer d’une autorisation distincte de
maintenance conditionnelle des deux documents déjà présents et exploitables,
dans leur seul périmètre autorisé. Ils n’exécutent pas ACL et ne réappliquent
pas sa validation préalable ; leurs propres phases de lecture seule, décisions
préalables et mandats restent obligatoires. Cette maintenance ne permet
ni initialisation de la cartographie ou du registre des codes, ni reconstruction
globale, ni attribution ou renumérotation de code de lot. Le maintien ciblé des
sous-lots suit la troisième partie et l’autorisation propre à chaque prompt.
Lire les conventions d’ACL ne vaut jamais invocation de son processus.

Respecter `AGENTS.md`, les exclusions et les sources de vérité du projet.
Ne lire ni secret, ni fichier exclu. Ne sortir de la racine cible pour aucune
écriture. Ne modifier ni code, ni exigence normative, ni scénario, ni statut,
ni case de tâche, ni preuve ou statistique historique. Les annotations
documentaires de normalisation des sous-lots dans les supports validés sont
permises selon la troisième partie, sans modifier les tâches existantes.
Aucun archivage,
réouverture, synchronisation de canon, renommage, déplacement, suppression,
commit, tag, push, installation ou opération réseau n’est autorisé.

## 2. Inventaire exhaustif en lecture seule

Lire les éléments nécessaires dans l’ordre défini ci-dessus : règles, projet,
cadrage technique, construction, environnement, `DEVELOPMENT_MAP.md`, puis
configuration, spécifications et changes OpenSpec, conventions et artefacts
concernés. Inventorier tous les dossiers de change
actifs et tous ceux sous `openspec/changes/archive/`, pas seulement les
récents. Distinguer un dossier de rangement d’un véritable change selon les
artefacts et conventions observés. Un dossier incomplet reste à signaler,
jamais à ignorer silencieusement.

Pour chaque change, relever :

- identifiant technique et chemin exact, état actif ou archivé ;
- objectif, domaine documenté et artefacts présents ;
- code propre trouvé, emplacement et preuve exacte de son attribution ;
- autres codes rencontrés, avec leur rôle de dépendance ou de référence ;
- statut `CODÉ`, `SANS CODE`, `AMBIGU` ou `NON VÉRIFIABLE` ;
- proposition éventuelle et fichiers à annoter.

Examiner le registre existant, les métadonnées documentées, `proposal.md`,
les titres, `README.md` et les autres artefacts nécessaires à la résolution.
L’absence de préfixe dans un titre ne démontre pas l’absence de code.
Ne pas attribuer au change le code d’une dépendance cité dans son texte,
ni assimiler un « lot 01 » local à une série globale sans preuve.

Contrôler l’unicité sur l’ensemble actif et archivé, y compris les codes
réservés explicitement dans les sources autorisées et les réservations
historiques traçables des archives retirées. Identifier les doublons,
les codes contradictoires et les références devenues ambiguës. Un même
identifiant technique dans plusieurs emplacements doit être expliqué ; ne
pas fusionner arbitrairement deux dossiers ni leur attribuer deux codes.
Un code déjà attesté mais absent du titre est à consolider, pas à recréer.

Ne pas suivre un lien symbolique hors de la racine ou vers une source
exclue. Distinguer absence, accès impossible et analyse incomplète. Si une
partie nécessaire à la recherche des collisions est inaccessible, rester
au diagnostic et ne pas présenter l’allocation globale comme sûre.
Sans OpenSpec ou sans change, conclure `NON APPLICABLE` ou `AUCUNE
ATTRIBUTION NÉCESSAIRE` pour cette première partie, sans créer d’arborescence
artificielle ni de cartographie vide. Préserver une cartographie existante
et signaler son éventuelle divergence avec le périmètre observé.

## 3. Convention et allocation proposées

Conserver chaque code existant vérifié à l’identique. Ne jamais renuméroter
les changes pour combler des trous ou améliorer leur classement. Une
collision existante est rapportée avec les sources contradictoires et une
décision séparée ; elle n’autorise pas une correction automatique.

Lorsque des codes de lot existent, prolonger leur logique pour les changes
manquants : mêmes familles, préfixes, séparateurs, largeur numérique et
règles de rattachement, dans la mesure où elles sont établies et compatibles
avec le volume. Expliquer la convention déduite à partir des attributions
attestées, sans imposer un nouveau système à côté de celui du projet.
Proposer une famille supplémentaire uniquement si aucun domaine existant
ne couvre le change, en conservant la logique commune et en justifiant cet
ajout. Si plusieurs conventions coexistent, identifier leur périmètre avant
d’attribuer les codes ; soumettre les ambiguïtés à décision sans uniformiser
ni renuméroter les codes acquis.

Chaque code proposé doit suivre une logique en fonction du change OpenSpec
concerné : son objectif, les capacités visées, les responsabilités et le
périmètre décrits dans ses artefacts justifient le choix de la famille et du
préfixe. Le seul nom du dossier ou le thème général du projet ne suffit pas.
Cette logique s’applique aussi au rattachement aux séries déjà existantes.

Si aucun code n’existe, construire une convention explicite à partir des
domaines fonctionnels, composants, responsabilités ou types de travaux
documentés dans les cadrages et les changes. Proposer des préfixes courts,
significatifs et distincts, suivis d’un numéro séquentiel dans chaque famille.
Par exemple, `AUTH01` ou `API01` ne sont pertinents que si ces domaines sont
effectivement établis dans le projet ; ces exemples ne sont pas des familles
imposées. Définir pour chaque préfixe sa signification, son périmètre et sa
règle de rattachement. Un change transverse reçoit une famille justifiée par
sa responsabilité principale ou une catégorie transverse documentée, sans
créer systématiquement une famille par change.

Ne jamais proposer de série générique `LOTxxx`, `LOT0001` ou équivalente
sans signification liée au projet. Ne pas remplacer ce préfixe par un autre
sigle arbitraire pour contourner cette règle. Cette interdiction concerne
les nouvelles propositions ; les codes existants restent conservés, même
s’ils suivent une ancienne convention générique. La convention proposée et
ses familles restent soumises à la validation explicite après rapport.

Réserver les codes existants et explicitement réservés dans tous les états.
Pour une série numérique, proposer par défaut des valeurs au-delà du plus
grand numéro déjà utilisé ou réservé ; adapter la largeur au volume sans
modifier les anciens codes. Décrire le tri déterministe des nouveaux
candidats, par exemple date de création documentée puis identifiant technique
et chemin, avec départage explicite des dates inconnues. Ce tri n’exprime
ni priorité métier, ni ordre de réalisation, ni antériorité certifiée.

Chaque proposition relie exactement un code à un change et cite les preuves
du domaine retenu. Ne pas inventer une classification à partir du seul nom.
Si le domaine est incertain, présenter les rattachements possibles et la
décision nécessaire, sans attribuer un code générique par défaut.
Distinguer les attributions nouvelles des consolidations de codes
existants et des arbitrages encore nécessaires.

## 4. Rapport préalable et attente de validation

Présenter le rapport dans la conversation, sans écrire de fichier :

1. racine cible, périmètre réellement examiné et limites d’accès ;
2. totaux actifs et archivés, chacun ventilé par statut, avec sommes vérifiées ;
3. convention constatée, sources, séries occupées et réservations ;
4. inventaire des codes conservés, anomalies et décisions nécessaires ;
5. tableau complet des attributions et consolidations proposées : chemin,
   état, code existant, code proposé, titre avant/après, justification et
   fichiers concernés ;
6. contenu et emplacement du registre, modifications exactes des supports,
   contrôles prévus, risques et exclusions ;
7. proposition de création ou d’actualisation de `DEVELOPMENT_MAP.md` à la
   racine, selon la seconde partie : contenu exact, diagrammes, sources,
   incertitudes, orientation de progression et contrôles ;
8. plan global de convergence des sous-lots selon la troisième partie :
   inventaire, correspondances anciennes/nouvelles, tâches rattachées,
   contenus exacts, supports, couverture et cas en attente ;
9. demande de validation explicite du plan identifié, éventuellement par
   sous-ensemble ou volet clairement délimité.

Ne pas remplacer le tableau complet par quelques exemples. Pour un volume
important, présenter plusieurs tableaux dans la conversation. Nommer le plan
ou sa révision afin que la validation désigne une proposition précise.

Après attribution, le titre principal du change dans `proposal.md` porte
systématiquement son code sous la forme `# <CODE> — <Titre du change>`.
Préserver le libellé du titre et lui ajouter uniquement le préfixe validé.
Un titre qui porte déjà le bon code reste inchangé, sans préfixe en double
ni normalisation esthétique de son séparateur. Un code attesté ailleurs mais
absent du titre donne lieu à une consolidation proposée dans le rapport,
avec le même code, jamais à une nouvelle attribution.

Si le document n’a pas de titre principal, proposer l’ajout de ce titre
avant les sections existantes, avec un libellé fondé sur l’objectif documenté
et soumis à validation. Si `proposal.md` est absent, proposer le titre d’un
artefact documentaire existant adapté, ou un fichier `LOT_CODE.md` portant
ce titre ; ne pas créer une proposition historique fictive. Une ligne
« Code de lot : `<CODE>` » déjà présente reste cohérente et conservée ;
elle ne remplace pas le préfixe du titre et n’est pas ajoutée en doublon.

Conserver les noms de dossiers, identifiants techniques et chemins des
changes. Vérifier les liens vers le titre modifié : préserver les ancres
existantes référencées, ou soumettre les adaptations minimales des liens
au rapport avant écriture. Aucun lien cassé ne peut être présenté comme
une modification terminée.
Ne pas ajouter de clé non documentée à `.openspec.yaml`. Éviter de propager
le code dans tous les fichiers ou de remplacer les références historiques.

Inclure obligatoirement l’état de `openspec/BATCH_CODES.md` dans le rapport
et proposer ses seules écritures nécessaires dans le plan soumis à validation.
Ne l’écrire que si ce volet est explicitement validé. Ce fichier est l’index
de correspondance entre les codes de lot et les changes actifs ou archivés du projet. S’il
existe déjà, le mettre à jour sans perdre les informations utiles ; sinon,
le créer en fin de job. Exploiter les registres antérieurs comme sources,
signaler leurs divergences et ne pas les supprimer ou renommer implicitement.

Conserver les changes sans code attesté dans une section distincte d’entrées
provisoires « code non attribué », identifiées par leur identifiant technique,
leur chemin et leur source. Ces entrées ne sont ni des codes ni des réservations
et ne comptent pas parmi les correspondances code/change vérifiées. Après
attribution validée, remplacer l’entrée provisoire par la correspondance
attestée et actualiser les liens sans doubler le change. Une attribution non
autorisée ou encore ambiguë conserve son entrée provisoire et sa décision
en attente ; aucune couverture complète des codes n’est alors revendiquée.

Pour chaque correspondance vérifiée, renseigner le code, l’identifiant
technique du change, son titre, son état actif ou archivé, un lien vers son
dossier et la preuve d’attribution. Les chemins sont relatifs à `openspec/`.
L’index couvre aussi les codes conservés ; son organisation facilite les
contrôles d’unicité. Signaler comme annotation rétrospective datée les
attributions nouvelles aux archives, sans les faire passer pour leur code
d’origine et sans réécrire leur date de création.

État obligatoire après présentation : `ATTENTE_VALIDATION`. Sans accord,
s’arrêter à ce rapport. Une restriction ou un refus conserve ce statut pour
les entrées non autorisées. Ne pas appliquer de sélection automatique à la
place de la décision attendue.

## 5. Application du seul plan validé

Après validation explicite, relire les fichiers concernés et vérifier que
l’inventaire, les codes occupés, les réservations et le plan sont encore
actuels. Un accord acquis après rapport reste valable à la reprise si ses
préconditions le sont ; ne pas redemander le même accord après interruption.
Si une écriture concurrente invalide une attribution, suspendre les entrées
affectées et présenter le plan révisé avant de les appliquer. Ne pas
renuméroter silencieusement le plan approuvé.

Appliquer les annotations minimales dans les seuls fichiers
validés. Préserver les modifications préexistantes et concurrentes. Une
archive reste close ; l’annotation ne revalide ni ses tâches, ni ses tests,
ni son implémentation. Aucune production ou régénération de `STATISTICS.md`
n’est déclenchée par cette opération documentaire.

En fin de job, avant la restitution finale, si ce volet est explicitement
validé et qu’une écriture est nécessaire, créer ou actualiser
`openspec/BATCH_CODES.md` à partir des attributions réellement présentes et
vérifiées, y compris les codes conservés. Ne pas y présenter une attribution
seulement proposée comme réalisée. Traiter chaque attribution et son entrée
d’index comme une unité cohérente à vérifier avant clôture. En cas d’échec
partiel, consigner la couverture réelle et les entrées non résolues sans
inventer leur code ; corriger dans le périmètre validé sans annuler les
modifications d’autres travaux. Si la production de l’index échoue, reprendre
ce seul travail sans réattribuer les codes déjà vérifiés et ne pas déclarer
le job terminé.

Créer ou actualiser ensuite `DEVELOPMENT_MAP.md` si ce volet est validé,
selon la seconde partie, à partir des codes réellement attestés. Un échec
de cartographie ne remet pas en cause les attributions déjà vérifiées ;
reprendre uniquement le travail restant autorisé et signaler le bilan partiel.

## 6. Vérifications, idempotence et restitution

Après les écritures, vérifier :

- encodage UTF-8, fins de ligne LF et contenu réellement modifié ;
- préservation exacte des codes existants et des contenus hors annotations ;
- unicité globale, absence de code réutilisé et correspondance code/change ;
- concordance entre registre et supports, chemins et liens valides ;
- si le volet registre est validé, présence de `openspec/BATCH_CODES.md`
  et exhaustivité de ses correspondances
  vérifiées sur le périmètre annoncé, changes actifs et archivés compris ;
- entrées provisoires sans code distinguées des correspondances vérifiées,
  couverture partielle et décisions restantes explicitement signalées ;
- présence du bon code dans le titre principal de chaque change traité,
  sans préfixe en double, avec libellé conservé ou explicitement validé ;
- mêmes identifiants et dossiers, états et preuves historiques préservés ;
- couverture du périmètre approuvé, sommes des inventaires et entrées restantes.

Utiliser les contrôles documentaires et OpenSpec applicables, sans effet
mutant. Une validation des changes actifs seule ne couvre pas les archives :
contrôler aussi leurs annotations et liens. Signaler les vérifications
indisponibles, non exécutées ou échouées. Ne pas lancer de tests produit ou
de construction sans rapport avec ces seules annotations, et ne pas prétendre
qu’un contrôle documentaire prouve leur validité fonctionnelle.

Une seconde exécution sur le même état ne doit proposer aucun nouveau code,
renuméroter, ajouter de ligne en double ni réécrire le registre sans nécessité.
À la reprise, confronter le plan approuvé aux attributions déjà présentes,
puis poursuivre uniquement les entrées restantes encore valides.

Restituer le périmètre initial, le plan validé, les attributions réalisées,
les codes conservés, les fichiers modifiés, les résultats réels des contrôles
et les anomalies ou décisions restantes. Employer `TERMINÉ` uniquement si
tout le périmètre validé des trois parties est couvert sans anomalie non
résolue, cartographie et sous-lots compris lorsqu’ils sont approuvés ; préciser si
ce périmètre est partiel. Sinon, annoncer `PARTIEL`, `BLOQUÉ` ou
`ATTENTE_VALIDATION` avec les raisons exactes. L’absence totale de manque
et de consolidation nécessaire conduit à `AUCUNE ATTRIBUTION NÉCESSAIRE`
pour la première partie ; restituer séparément le résultat de la cartographie.
Si seuls l’index ou la cartographie manquent ou doivent être actualisés,
proposer uniquement les écritures nécessaires au rapport, attendre leur
validation explicite, puis les réaliser en fin de job. Si tout est
déjà cohérent, conserver les fichiers sans réécriture inutile.

# SECONDE PARTIE — Development Map : cartographie et progression du développement

## 1. Objectif et périmètre

Construire et maintenir une cartographie du développement du projet dans le
fichier `DEVELOPMENT_MAP.md`, à la racine réelle du projet dans lequel ACL
est mandaté.

Cette cartographie relie :

- les codes de lot existants ou attribués après validation dans la première
  partie ;
- les changes OpenSpec correspondants, actifs et archivés ;
- leurs dépendances et interdépendances documentées ;
- leur avancement vérifiable ;
- les ensembles et sous-ensembles fonctionnels ou techniques auxquels ils
  appartiennent.

Conserver tous les codes existants vérifiés. La cartographie ne renumérote
aucun lot, ne modifie aucun identifiant technique et ne crée pas une seconde
nomenclature.

Son rôle principal est d’aider les prompts de session de codage à sélectionner
un change selon une logique de progression : favoriser les changes réalisables
avec peu de dépendances non satisfaites, puis les changes dont la réalisation
débloque d’autres travaux.

Réduire les démarrages prématurés et les clôtures pour dépendances manquantes.
Cet objectif ne justifie jamais de masquer un blocage, de contourner un
prérequis ou d’omettre un `BLOCKERS.md` exigé par le processus applicable.

## 2. Sources, preuves et limites

S’appuyer sur les cadrages autorisés du projet, les spécifications OpenSpec,
les artefacts des changes, le registre des codes de lot et les preuves
accessibles.

Lire les `BLOCKERS.md` existants pour les changes examinés. Vérifier leurs
constats par des contrôles ciblés autorisés lorsqu’ils influencent la
sélection ; un ancien rapport ne prouve pas à lui seul qu’une dépendance
reste bloquante ou qu’elle est désormais satisfaite.

Pour chaque information structurante, conserver une référence à sa source
et distinguer :

- **fait documenté** : relation ou état explicitement décrit ;
- **fait vérifié** : constat confirmé par une preuve ou un contrôle daté ;
- **hypothèse à confirmer** : interprétation utile, présentée séparément et
  exclue des décisions automatiques.

Ne pas déduire une dépendance du seul préfixe d’un code, de la proximité des
dossiers, d’un thème commun ou d’un ordre numérique.

Une tâche cochée, un change archivé et un composant effectivement disponible
constituent des informations distinctes. L’archivage d’un prérequis ne démontre
pas automatiquement sa livraison, son activation ou sa disponibilité dans
l’environnement nécessaire.

`DEVELOPMENT_MAP.md` est une synthèse de navigation et d’aide à la décision.
En cas de contradiction, les sources de vérité et preuves applicables
prévalent ; signaler et résoudre la divergence avant d’utiliser l’information
concernée.

## 3. Organisation du document

Créer `DEVELOPMENT_MAP.md` s’il est absent, après validation du plan d’écriture.
S’il existe, l’actualiser en préservant ses informations utiles, ses conventions
compatibles et les contributions étrangères au périmètre validé.

Classer chaque fichier séparément, y compris `openspec/BATCH_CODES.md` :

- **absent ou vide** : aucun fichier ou aucun contenu hors espaces ;
- **squelette sans données exploitables** : titres seuls, tableaux sans entrée
  réelle, diagrammes vides ou textes d’attente ;
- **document exploitable mais incomplet** : au moins une entrée identifiant
  un change réel, avec une source vérifiable ;
- **document illisible ou incohérent** : données inaccessibles ou contradictoires
  à diagnostiquer, jamais à considérer comme une disponibilité acquise.

ACL peut proposer l’initialisation, la complétion ou la reconstruction minimale
nécessaire, après diagnostic et validation explicite de son plan et des fichiers.
Les sessions consommatrices ne créent ni ne remplissent les fichiers absents,
vides ou réduits à un squelette ; elles recommandent simplement ACL et poursuivent
le travail autorisé à partir des preuves accessibles. Elles amendent les seuls
documents exploitables, pour les seules entrées affectées par une création
autorisée de change, une modification autorisée d’un change existant ou d’une
spécification (périmètre, tâches prévues, couverture documentaire, dépendances),
une tâche validée puis cochée, un archivage autorisé réussi ou un retrait
attesté selon le contrat ACL des prompts qui écrivent dans OpenSpec. Cette maintenance
couvre aussi le constat ou la résolution d’un blocage sur preuves, dont un
`BLOCKERS.md` autorisé, la mise en place autorisée et vérifiée d’un prérequis
modifiant la réalisabilité, et une nouvelle preuve de revalidation ou une preuve
invalidée affectant une information actuelle de validation, de disponibilité
ou de réalisabilité. Elle dépend toujours des phases et autorisations propres
au prompt : un diagnostic en lecture seule ne permet aucune écriture.
Référencer les preuves datées, préserver les états historiques et ne pas
assimiler revalidation, livraison et activation ni modifier les cases d’une
archive. Vérifier les amendements avant l’unité métier suivante ou la
restitution finale ; les mandats documentaires unitaires restent possibles
pour les profils historiques. Pour une clôture de blocage, traiter le delta avant
libération des ressources nécessaires. Si une autorisation manque, qu’un gel
demeure ou qu’une écriture sûre est impossible, consigner les amendements en
attente et leurs motifs dans les seules sorties déjà autorisées, sans annoncer
une maintenance réussie ni rouvrir automatiquement une session clôturée.
Après archivage, vérifier aussi les amendements avant tout commit local ou
publication prévus. Cette maintenance ne transforme pas un
blocage en clôture réussie et ne permet aucune complétion ou reconstruction
globale.

Un fichier exploitable peut être amendé indépendamment de l’autre ; limiter
les contrôles croisés aux données accessibles et signaler la couverture
partielle. Une anomalie localisée laisse utilisables les autres entrées
vérifiées. Ne réparer ni exploiter une information contradictoire sans décision
et preuve suffisantes. Un change absent d’un document incomplet n’est pas
réputé sans dépendance ou réalisé.

Le document contient :

1. **Périmètre et fraîcheur** : date du relevé, couverture, sources, limites
   et contrôles effectués.
2. **Vue d’ensemble** : diagramme des lots et de leurs relations.
3. **Vues détaillées**, si nécessaires pour conserver une lecture claire.
4. **Registre des lots et changes** : identité, rattachement, avancement et
   preuves.
5. **Registre des dépendances** : nature, condition attendue, satisfaction
   et sources.
6. **Orientation de la progression** : candidats réalisables, ordre argumenté
   et conditions de réexamen.
7. **Incertitudes et anomalies** : relations non confirmées, cycles, données
   manquantes et divergences.
8. **Légende complète**, en fin de document.

Utiliser des liens relatifs vers les artefacts du projet. Indiquer la date
de vérification des informations susceptibles d’évoluer.

## 4. Diagrammes, ensembles et sous-ensembles

Utiliser des diagrammes Mermaid intégrés au Markdown, accompagnés de tableaux
textuels permettant de comprendre la cartographie sans rendu graphique.

Chaque nœud portant un code attesté affiche au minimum ce code de lot et un
libellé court. Pour un change sans code attesté, utiliser son identifiant
technique comme repère provisoire, avec le libellé « code non attribué » et
un style distinct expliqué dans la légende. Ce repère n’est ni un code de lot
ni une réservation ; aucune dépendance ou progression n’est inventée.
Après attribution validée, le remplacer par le code attesté et actualiser les
liens sans doublonner le change. Le registre associé conserve l’identifiant
technique exact, la source et le lien vers le change ; ses entrées provisoires
restent séparées des correspondances code/change vérifiées.

La vue d’ensemble couvre tous les lots identifiés. Lorsque le volume empêche
une lecture claire, répartir la représentation entre une vue générale et des
vues détaillées reliées, sans omission silencieuse.

Regrouper les lots dans des ensembles et sous-ensembles uniquement lorsque
cette organisation est justifiée par les cadrages ou artefacts du projet :
domaine, composant, espace numérique commun, responsabilité ou autre découpage
documenté.

Ne prédéfinir aucun nom de projet, famille ou architecture. Les préfixes
existants peuvent aider à la lecture, mais ne suffisent pas à établir un
regroupement.

Un regroupement visuel exprime une appartenance ; il ne constitue pas une
dépendance. Les regroupements ne créent aucun nouveau code de lot.

Employer une convention unique :

**`A → B` signifie : A dépend de B.**

La flèche part du lot dépendant et pointe vers son prérequis. Préciser cette
convention près du premier diagramme et dans la légende finale.

Étiqueter les relations lorsque leur sens nécessite une précision : contrat
requis, disponibilité d’un service, réalisation, intégration, qualification
ou autre condition documentée. Une dépendance limitée à une phase ne rend
pas automatiquement tout le change irréalisable.

Utiliser des styles et pictogrammes sobres, toujours doublés d’un libellé
textuel. La couleur seule ne doit porter aucune information indispensable.

## 5. Dépendances et interdépendances

Appliquer la [méthode de décision par candidat](SCM.md#méthode-de-décision-par-candidat)
pour la fiche, le classement par phase et la justification du contrat.
Ce renvoi ne lance pas SCM et n'importe aucune autorisation ni sa CI/CD ;
les décisions de sélection et de clôture restent celles du présent processus.

Pour chaque relation, renseigner :

- lot et change dépendants ;
- prérequis concerné, interne ou externe ;
- nature de la dépendance ;
- phase ou tâches affectées ;
- condition précise permettant de la considérer satisfaite ;
- état `SATISFAITE`, `NON SATISFAITE` ou `NON VÉRIFIÉE` ;
- source et preuve datée, lorsqu’elle existe.

Distinguer les dépendances directes des dépendances transitives. Ne pas
multiplier les flèches transitives si elles rendent le diagramme illisible ;
conserver leur effet dans l’analyse de progression.

Qualifier séparément l'état du prérequis et son effet bloquant sur chaque
opération : conception, réalisation, tests locaux, intégration ou validation
finale. Le statut ouvert d'un fournisseur ou une chaîne transitive ne suffit
pas à bloquer tout le change. Rechercher les parties utiles réalisables sur
interfaces, schémas et comportements validés, avec contrôles locaux conformes,
même si le fournisseur réel reste absent. Les doubles et fixtures ne prouvent
pas son intégration et ne remplacent ni permission ni réservation.
Une inconnue ne se propage qu'aux opérations qui en ont réellement besoin.
Avant de classer globalement `BLOQUÉ`, examiner tâches, parties utiles et
prérequis internes autorisés et justifier qu'aucune opération utile ne peut
avancer ; sinon conserver l'état partiel ou non vérifiable approprié.
Cette analyse ne modifie aucun critère et ne lance aucune implémentation.

Une interface partagée ou une coordination souhaitable ne constitue pas
nécessairement une dépendance bloquante. Qualifier son effet réel.

Représenter une dépendance réciproque par deux relations dirigées et expliquer
la condition attendue dans chaque sens. Détecter les cycles plus longs et
les signaler explicitement.

Pour un cycle, identifier les éventuelles unités indépendantes, les contrats
intermédiaires ou les décisions nécessaires pour permettre une progression.
Ne pas inventer une solution ni proposer une modification fonctionnelle comme
déjà autorisée.

## 6. Avancement et réalisabilité

Présenter séparément l’avancement documentaire et la possibilité de poursuivre
le développement.

L’avancement mentionne, selon les preuves disponibles :

- état actif ou archivé ;
- tâches validées et total des tâches, si ce comptage est fiable ;
- réalisations et validations acquises ;
- validations, intégrations ou qualifications restantes ;
- livraison et activation, uniquement lorsqu’elles sont explicitement prouvées.

Un ratio de tâches reste un indicateur documentaire ; il ne mesure pas à lui
seul le pourcentage de réalisation fonctionnelle du lot.

Classer chaque change actif :

| État | Signification |
|---|---|
| `RÉALISABLE` | Les prérequis des travaux visés sont vérifiés et disponibles. |
| `PARTIELLEMENT RÉALISABLE` | Des unités indépendantes peuvent avancer ; d’autres restent empêchées. |
| `BLOQUÉ` | Aucune unité restante du périmètre examiné ne peut avancer avec les prérequis actuels. |
| `À VÉRIFIER` | Les informations disponibles ne permettent pas de conclure. |

Préciser les unités concernées, les preuves et les conditions de réexamen.
Un état inconnu ne doit être assimilé ni à une disponibilité ni à un blocage
démontré.

## 7. Orientation du choix des sessions de codage

La cartographie fournit une pondération argumentée aux prompts qui doivent
sélectionner un change. Elle ne lance aucun prompt, ne sélectionne aucun
travail hors périmètre et ne remplace aucune validation requise.

Appliquer d’abord les contraintes impératives : demande explicite du développeur,
cible imposée, périmètre autorisé, décisions validées et prérequis techniques.

Pour les candidats restant admissibles, examiner dans cet ordre :

1. **Réalisabilité immédiate** : privilégier les travaux dont les prérequis
   sont vérifiés.
2. **Prérequis et finalisation** : comparer les besoins des opérations
   accessibles ; exposer séparément dépendances futures et risques de reprise,
   sans pénaliser une unité locale utile par leur seul nombre.
3. **Effet de déblocage** : privilégier les travaux qui rendent réalisables
   d’autres changes, en distinguant l’effet direct de l’effet transitif.
4. **Progression vérifiable** : favoriser une unité cohérente pouvant être
   réalisée et validée dans la session.
5. **Effort et incertitude** : utiliser les estimations documentées ; signaler
   celles qui manquent.

Ne pas traiter toutes les dépendances comme équivalentes. Un prérequis externe
indisponible peut peser davantage que plusieurs dépendances internes déjà
presque satisfaites.

Présenter une courte liste ordonnée de candidats avec les motifs du classement,
les unités réalisables, les prérequis et les bénéfices attendus. Expliquer les
arbitrages ; ne pas produire un score numérique donnant une précision
artificielle. Une formule chiffrée ne peut être utilisée que si ses critères
et pondérations sont explicitement définis et validés.

Avant d’engager le change retenu, le prompt de session revérifie les informations
déterminantes. La cartographie constitue un point de départ daté.

Lorsqu’un change est partiellement réalisable, ne recommander son engagement
que si les unités indépendantes sont identifiées et suffisamment utiles.
Lorsque tous les candidats sont bloqués ou non vérifiables, restituer les
dépendances et décisions nécessaires sans démarrer une session vouée à
s’arrêter immédiatement.

## 8. Rapport préalable et application validée

Inclure cette seconde partie dans le rapport préalable ACL, avec :

- l’état du fichier existant ou le constat de son absence ;
- la structure et les diagrammes proposés ;
- les regroupements et leurs justifications ;
- les relations établies et les hypothèses séparées ;
- les états d’avancement et de réalisabilité ;
- l’orientation proposée pour la progression ;
- le contenu exact des écritures et les contrôles prévus.

Lors de l’exécution d’ACL, attendre la validation explicite avant toute création
ou modification de `DEVELOPMENT_MAP.md`. Une validation limitée aux codes de lot ou à
`BATCH_CODES.md` n’autorise pas implicitement cette cartographie.

Après accord, utiliser uniquement les codes effectivement attestés ou attribués
et vérifiés. Ne pas présenter une attribution proposée comme acquise.

La cartographie peut être validée et actualisée indépendamment d’une nouvelle
attribution de codes. Dans ACL, chaque volet d’écriture doit être explicitement
validé, y compris le registre s’il nécessite un amendement. La maintenance
conditionnelle autorisée par les prompts consommateurs conserve son propre
régime d’autorisation, les mêmes exigences de preuve et les limites décrites
en première partie. Un fichier non approuvé reste inchangé, même s’il est
absent ou incomplet ; signaler cette limite sans annoncer une couverture
globale ni bloquer le seul volet approuvé.

## 9. Vérifications et restitution

Vérifier :

- la conservation exacte des codes existants ;
- la correspondance avec `openspec/BATCH_CODES.md` et les artefacts des changes ;
- la couverture annoncée, sans omission silencieuse ;
- le sens et la justification des flèches ;
- la visibilité des cycles et des dépendances externes ;
- la distinction entre avancement, réalisabilité, livraison et activation ;
- la validité des liens et de la syntaxe Mermaid ;
- le rendu des diagrammes lorsqu’un outil adapté est disponible ;
- l’encodage UTF-8, les fins de ligne LF et l’absence de modification hors
  périmètre.

Signaler toute vérification indisponible ou échouée. Une seconde exécution sur
les mêmes sources ne doit produire ni doublon, ni renumérotation, ni réécriture
inutile.

La restitution précise la couverture réelle, les informations non vérifiées,
les principaux chemins de progression et les décisions restantes.

La légende finale explique tous les états, symboles, regroupements et types
de relations, et rappelle :

**`A → B` signifie que A dépend de B.**

# TROISIÈME PARTIE — Normalisation des sous-lots et convergence des changes

## 1. Responsabilité globale d’ACL

ACL porte la convention commune des sous-lots et la convergence documentaire
de tous les changes actifs et archivés du périmètre validé. Lors de son
exécution, inventorier puis régénérer ou compléter les supports de
normalisation à partir des artefacts réels, après rapport et validation
explicite de ce volet. Une validation des codes ou de la cartographie ne
vaut pas validation de cette convergence. Modifier ce prompt n’exécute
aucune normalisation dans un projet consommateur.

Préserver les groupes de tâches, leurs identifiants, les numéros et libellés
des tâches existantes, leurs cases, critères et preuves. Les formats locaux
`1`, `2` ou `1.1`, `1.2` restent valables. Un sous-lot est une unité
cohérente de réalisation et de validation rattachée à une ou plusieurs tâches
d’un même change ; il ne remplace ni une tâche, ni un code de lot, ni un RUN.

## 2. Convention commune et stabilité

Le titre est `<CODE>-SL<NN> — <Libellé descriptif>`, par exemple
`C08-SL01 — Publication du marqueur`. L’exemple ne fixe aucun domaine
ni code de projet. Le préfixe est exclusivement le code attesté du change.

La séquence commence à `SL01`, utilise au moins deux chiffres et croît
au-delà du plus grand numéro utilisé ou réservé pour ce change ; au-delà
de 99, poursuivre par `SL100` sans modifier les anciens identifiants.
Ce numéro identifie le sous-lot ; il ne prescrit pas son ordre de réalisation.
Réserver aussi les identifiants abandonnés ou remplacés. Ne jamais renuméroter,
réutiliser un identifiant, fusionner ou scinder silencieusement des unités.
Conserver les identifiants conformes acquis ; une correction de collision
nécessite un arbitrage traçable. Dans plusieurs emplacements historiques du
même change logique, réconcilier la même séquence et les mêmes unités.

Sans code attesté ou en cas d’ambiguïté sur le change, utiliser son identifiant
technique et un repère provisoire « code non attribué », sans fabriquer un
identifiant `SL` définitif. Dans ACL, résoudre l’attribution validée avant
la normalisation définitive ; hors ACL, signaler la convergence en attente
sans bloquer le seul travail indépendant déjà autorisé.

Conserver les noms historiques tels que `Base8` comme libellés ou alias
traçables, sans écraser les anciennes références. Pour une tâche sans numéro,
utiliser sa section et son libellé exact comme repère, sans la renuméroter.

## 3. Support, contenu et couverture

Le support de référence est une section `## Sous-lots normalisés` dans
le `tasks.md` existant du change. Réutiliser une section équivalente déjà
exploitable et annoncer son emplacement. Ne pas créer un deuxième registre
concurrent. Si `tasks.md` manque, proposer dans le rapport un support
documentaire existant adapté ; ne pas fabriquer de tâches historiques.

Pour chaque sous-lot, renseigner :

- identifiant stable, libellé et éventuels alias historiques ;
- tâches concernées, objectif et périmètre, avec fichiers ou composants visés ;
- dépendances et prérequis, internes ou externes ;
- critères de validation, contrôles prévus et liens vers les preuves disponibles ;
- état documentaire observé, date, source et limites de cette observation.

Distinguer au minimum `À FAIRE`, `EN COURS`, `RÉALISÉ À VALIDER`,
`VALIDÉ`, `BLOQUÉ`, `ABANDONNÉ` et `NON VÉRIFIABLE`. Un état
`VALIDÉ` exige une preuve identifiée avec sa date et sa portée ; une
validation historique reste explicitement historique, sans requalification
de l’état courant. Une mesure absente reste non vérifiable.

Relier toutes les tâches du périmètre aux unités nécessaires et justifiées.
Une tâche peut constituer à elle seule un sous-lot ; ne pas multiplier
artificiellement les découpages. Un regroupement de plusieurs tâches doit
être techniquement cohérent et justifié. Une unité partielle validée ne
suffit pas à cocher une tâche dont les critères ne sont pas tous satisfaits.
Le titre ou l’identifiant d’un sous-lot ne prouve aucune réalisation.

## 4. Inventaire, plan de convergence et application globale

Compléter l’inventaire ACL avec tous les `tasks.md` actifs et archivés,
les unités nommées ailleurs et leurs rattachements documentés. Distinguer
`CONFORME`, `À NORMALISER`, `AMBIGU` et `NON VÉRIFIABLE`, avec
totaux séparés et couverture réelle. Ne pas interpréter un nom de décision,
de scénario ou de preuve comme un sous-lot sans justification.

Inclure dans le rapport préalable, pour chaque change, la correspondance
complète ancien repère → identifiant normalisé → tâches, les unités proposées,
les dépendances, les critères, les sources et le contenu exact des fichiers
à régénérer ou compléter. Les unités encore à réaliser sont proposées depuis
les tâches existantes ; aucune exigence ou tâche supplémentaire n’est inventée.
Soumettre les cas ambigus et les limites d’accès à décision, sans revendiquer
une couverture globale non démontrée.

Après validation explicite du volet, relire les sources, réconcilier les
modifications concurrentes puis appliquer les seules écritures approuvées.
La régénération remplace uniquement les supports de normalisation identifiés,
en conservant leurs informations utiles ; elle n’écrase pas les autres
sections. Dans une archive, ajouter une annotation rétrospective datée et
la correspondance des repères, sans modifier cases, états de livraison,
preuves ou statistiques historiques, ni rouvrir, revalider ou réarchiver.

## 5. Revue de fond globale et plan de convergence

Examiner chaque unité du périmètre : objectif, tâches et fichiers concernés,
dépendances internes et externes, conditions de satisfaction, critères de
validation et preuves disponibles. Pour chaque dépendance et preuve, indiquer
la source, sa date, sa portée, le contrôle effectué et son résultat ; distinguer
ce qui est vérifié, non satisfait, contradictoire ou non vérifiable. Une case
cochée ou une archive ne prouve pas à elle seule la disponibilité actuelle.

Si la revue globale reste incomplète ou si les dépendances et preuves de chaque
unité ne sont pas toutes vérifiées, présenter dans la conversation un plan de
convergence, sans attendre une écriture et sans déclarer la revue achevée :

- pour chaque unité, identifier les vérifications restantes, leurs sources,
  prérequis, limites et conditions vérifiables d’achèvement ;
- présenter la liste exhaustive des corrections identifiées, fichier par fichier
  et unité par unité : chemin, état observé, modification proposée, justification
  et preuve, dépendances, ordre de traitement, validation nécessaire et contrôle
  attendu ; distinguer les fichiers à créer ou modifier des fichiers à vérifier ;
- relier chaque correction à l’écart constaté et préciser les décisions ou
  interventions externes nécessaires, sans créer d’exigence ni de preuve ;
- identifier les sources ou fichiers inaccessibles, les unités non examinées et
  les investigations nécessaires pour découvrir les corrections encore inconnues.
  Une couverture limitée interdit de qualifier d’exhaustive la liste de toutes
  les corrections possibles : préciser exactement le périmètre vérifié.

Proposer un ordre de résolution fondé sur les dépendances et des contrôles par
unité, puis une vérification globale de couverture et de cohérence. Actualiser
le plan après découverte d’un écart ou d’une preuve ; préserver l’historique et
ne pas assimiler une proposition à une correction réalisée. Le plan n’autorise
aucune écriture : les validations explicites des volets et les limites d’ACL
restent applicables, notamment la protection des archives et des preuves.

Déclarer la revue de fond globale achevée uniquement lorsque toutes les unités
du périmètre ont été examinées, que leurs dépendances et preuves nécessaires ont
été vérifiées selon leur portée, et que les écarts identifiés ont été résolus
et vérifiés. Citer la couverture et les preuves ; sinon restituer les éléments
restants et leur motif, avec l’état partiel ou bloqué applicable.

## 6. Maintien par les prompts de session et contrôles

Les prompts préparant ou amendant des changes appliquent cette même
convention aux unités créées, affectées ou nécessaires dans leur périmètre
autorisé. Ils maintiennent les correspondances et les preuves au fil du
travail ; ils ne lancent ni convergence globale ni ACL automatiquement.
La préparation décrit les contrôles futurs ; elle ne les annonce pas exécutés.
Une phase de lecture seule et une interdiction d’amender les tâches d’une
archive restent applicables : restituer les écarts dans les seules sorties
autorisées et les orienter vers ACL.

Avant clôture, vérifier séparément unicité des codes de lot et unicité des
sous-lots du change, stabilité des identifiants, rattachements aux tâches,
couverture, alias, liens, critères et preuves. Contrôler UTF-8/LF et l’absence
de modification des sources historiques protégées. Une seconde exécution
sur le même état ne crée ni identifiant, ni doublon, ni réécriture inutile.
Un échec est repris sur les seules entrées restantes, sans renumérotation.

La restitution ACL distingue les trois volets, les changes conformes ou
normalisés, les fichiers laissés inchangés et les décisions en attente.
`TERMINÉ` exige la couverture vérifiée du périmètre de normalisation validé ;
sinon restituer `PARTIEL`, `BLOQUÉ` ou `ATTENTE_VALIDATION`, avec motifs.

## Invocation et orientation DOP

Invocation directe : « Lance ACL selon ACL.md pour inventorier tous les
changes actifs et archivés de ce projet et présenter le rapport des codes
de lot proposés, de la Development Map dans `DEVELOPMENT_MAP.md` à la
racine et de la convergence globale des sous-lots ; attends ma validation
de chaque volet avant toute écriture. »

DOP détecte et recommande ACL ; il ne l’exécute pas automatiquement. Une
invocation explicite d’ACL ouvre son inventaire en lecture seule et ne saute
pas la validation après rapport. La convention et les attributions de chaque
projet restent propres à ce projet. Un besoin de normalisation des sous-lots
peut justifier ACL même si codes et cartographie sont déjà conformes.
L’orientation de progression de la
cartographie ne lance ni sélection effective ni session de codage.
