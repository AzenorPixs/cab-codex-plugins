# coding-session-autonomy Specification

## Purpose
Définir l’autonomie du codeur dans le change et son atelier isolé, les validations
de l’orchestrateur, le mode Codex direct et les frontières entre sessions.

## Requirements

### Requirement: Autonomie dans le mandat et atelier isolé
CAB SHALL permettre lectures et essais autonomes, avec atelier propre RW. Sous
mandat autonome, les chemins réservés SHALL être RW sans validation intermédiaire ;
code et tests SHALL être revus ensemble à la fin. Sans ce mandat, les écritures
hors atelier SHALL conserver leur validation préalable. Les accès web SHALL être
autorisés explicitement, les pairs protégés et toute extension arbitrée dans
l’autorité de l’orchestrateur ou du développeur.

#### Scenario: Livraison depuis l’atelier
- **WHEN** un RUN historique prépare un diff dans son atelier sans mandat autonome
- **THEN** le pilote valide le lot exact avant application au projet

#### Scenario: Mission autonome
- **WHEN** un mandat autonome couvre les chemins du change
- **THEN** les écritures ne demandent pas de validation intermédiaire et le code et les tests sont revus ensemble à la fin

### Requirement: Exécution autonome isolée de l’atelier
Le broker SHALL exposer atelier_execute et atelier_status pour un RUN armé.
Le contrôleur SHALL qualifier SID/RUN/génération/change et l’appel natif avant
lancement. Les essais SHALL être autonomes, avec projet/runtimes RO, atelier propre RW,
pairs masqués et réseau isolé. Dans un mandat autonomous-change-v1, les chemins
projet explicitement réservés et vérifiés SHALL aussi être RW.

#### Scenario: Essai sous le compte OpenCode
- **WHEN** le codeur lance un essai corrélé sans mandat autonome
- **THEN** seul son atelier permet les écritures et le projet reste RO

#### Scenario: Réponse d’essai perdue
- **WHEN** l’appel a déjà un reçu INTENT, RUNNING ou terminal
- **THEN** la même identité ne relance pas la commande et atelier_status consulte le reçu

### Requirement: Capacité locale d’isolation
Le lanceur SHALL utiliser bubblewrap disponible et qualifié. Son absence SHALL être un diagnostic de capacité, sans repli non isolé ni installation implicite. Les voies déjà autorisées SHALL rester utilisables.

#### Scenario: Isolation indisponible
- **WHEN** la capacité locale n’est pas disponible
- **THEN** aucun shell libre de remplacement n’est lancé ; le pilote peut utiliser une voie déjà autorisée ou qualifier une ressource supplémentaire

### Requirement: CAB direct explicite
Une session Codex MAY activer CAB direct explicitement. CAB SHALL collecter SGS et afficher le RUN/Stats/Archives/CCAB sans imposer OpenCode ou un orchestrateur fictif.

#### Scenario: Codex direct sans OpenCode
- **WHEN** CAB direct est demandé et OpenCode indisponible
- **THEN** le suivi direct et les fonctions statistiques autorisées restent utilisables

### Requirement: Sélection explicite du mode Web Monitor
La configuration OC_Codex_MODE SHALL accepter piloted par défaut ou direct explicitement. En mode direct le Web Monitor SHALL utiliser les sessions SGS directes sans sonder, démarrer ni attendre OpenCode. Cette configuration SHALL ne pas créer de RUN à elle seule ; la session native SHALL être enregistrée explicitement dans SGS.

#### Scenario: Moniteur direct indépendant
- **WHEN** OC_Codex_MODE vaut direct et une session CAB directe est enregistrée
- **THEN** le moniteur affiche cette session et ses statistiques sans dépendre du cycle de vie OpenCode

### Requirement: Ressources DevOps déclarées dans les ateliers
CAB SHALL exposer RO les outils/interpréteurs/bibliothèques locaux déclarés dans DEVOPS.md, leurs préfixes et liens nécessaires, sans exécuter le texte ni charger de secrets. L’inventaire SHALL être borné, consultable par atelier_status, actualisé avant tout nouvel essai et son SHA-256 conservé. Après régénération, un reçu existant SHALL être renvoyé sans relance. Les ressources indisponibles/protégées SHALL être signalées.

#### Scenario: Venv lié au Python DevOps
- **WHEN** DEVOPS.md déclare un interpréteur de venv dont le binaire cible dépend d’un préfixe externe
- **THEN** l’atelier peut exécuter cet interpréteur et charger ses bibliothèques, sans écrire dans le préfixe ni le projet

#### Scenario: Inventaire régénéré entre deux essais
- **WHEN** DEVOPS.md change avant une nouvelle identité d’essai
- **THEN** le catalogue et son empreinte sont actualisés ; une identité d’essai déjà enregistrée ne relance aucune commande

### Requirement: Ressources externes et protections conservées
Le catalogue SHALL identifier les voies techniques et réservations des ressources
externes. Une déclaration SHALL NOT allouer une ressource, exposer un secret ou
monter un socket de contrôle. Les accès web SHALL rester explicitement autorisés.
Les effets sous mandat autonome SHALL suivre ses contrôles mécaniques ; les autres
SHALL conserver leurs validations. Le lanceur SHALL protéger secrets et pairs,
avec seuls atelier et chemins du mandat RW.

#### Scenario: Docker et LXC déclarés
- **WHEN** un projet déclare un socket Docker et un conteneur LXC de test
- **THEN** le catalogue indique leur voie d’accès, sans monter le socket ni allouer une ressource

#### Scenario: Outils système avec identité et navigateurs locaux
- **WHEN** un exécutable requiert une identité Unix ou une configuration navigateur
- **THEN** le lanceur fournit une identité synthétique et les ressources RO nécessaires sans exposer les comptes privés

### Requirement: Atelier prioritaire pour les tests

Le cadrage SHALL définir les capacités et réservations des bancs autorisés.
CAB MUST limiter les écritures de test à l’atelier du RUN sous /tmp et
exposer les sources et la cible TED en lecture seule. Les prompts et
mandats MUST appliquer ce contrat commun.

#### Scenario: Recette exigeant un privilège absent de l’atelier

- **WHEN** le cadrage autonome couvre une ressource disponible et qualifiée
- **THEN** le codeur peut l’utiliser dans le périmètre autorisé sans arbitrage supplémentaire
- **AND** CAB vérifie la voie technique et la réservation du banc. Le protocole historique de justification LXC/Docker reste applicable aux autres RUN

#### Scenario: Navigateur ou outil générant un profil

- **WHEN** un test autorisé doit créer un profil, un cache, une capture, un journal ou un autre fichier
- **THEN** CAB MUST diriger les écritures vers l’atelier, y compris si l’environnement parent indique un répertoire temporaire différent

#### Scenario: Test TED sur les fichiers modifiés

- **WHEN** TED qualifie des fichiers modifiés sur l’hôte
- **THEN** CAB MUST exécuter le test depuis l’atelier et exposer les fichiers déployés réels en lecture seule, avec le même contrôle d’empreinte et de report

#### Scenario: Isolation indisponible

- **WHEN** une commande ou un banc demande un accès en écriture hors de l’atelier de test
- **THEN** CAB MUST refuser l’exécution avant cet effet

### Requirement: Prévol des règles MCP de session
Avant l'armement ou le transfert vers une session pilotée, CAB SHALL détecter une règle de session universelle qui soumet `cgpt-validation_broker_readiness` ou `cgpt-validation_request_validation` à ASK ou DENY. CAB SHALL exposer un diagnostic permettant à l'orchestrateur de choisir une politique compatible dans son mandat. Une politique héritée ou partielle SHALL NOT être présentée comme vérifiée sans observation native. Les protections shell, edit et web SHALL rester applicables.

#### Scenario: Règle de session masque une autorisation globale
- **WHEN** une règle de session universelle bloque une méthode MCP nécessaire
- **THEN** le prévol signale la méthode et refuse l'armement avant tout effet métier

#### Scenario: Pas de règle de session concluante
- **WHEN** aucune règle explicite universelle ne détermine l'accès à la méthode
- **THEN** CAB ne déduit pas une autorisation et le prévol natif reste requis

#### Scenario: Candidate de transfert incompatible
- **WHEN** une session candidate soumet une méthode MCP nécessaire à ASK ou DENY
- **THEN** le transfert est refusé avant toute modification du SID courant

### Requirement: Diagnostic de visibilité des méthodes d’atelier

Le protocole MUST documenter la vérification des permissions natives des méthodes `atelier_execute` et `atelier_status` lorsque l’atelier est nécessaire ou que leur discovery échoue. Dans le mandat existant, l’orchestrateur MAY corriger les seules règles du SID ciblé et MUST préserver les autres protections et vérifier la discovery avant usage.

#### Scenario: Règle universelle masque l’atelier
- **WHEN** le broker est connecté mais les deux méthodes sont masquées par deny dans la session
- **THEN** le propriétaire vérifie et corrige seulement les deux règles nécessaires, puis relit la policy et la discovery

#### Scenario: Session occupée ou frontière incertaine
- **WHEN** la session est active ou une permission est en attente
- **THEN** le protocole ne modifie pas sa politique avant réconciliation

### Requirement: Examen coordonné des bancs pertinents

Avant un blocage d’environnement, le codeur SHALL communiquer le critère empêché et les preuves disponibles. L’orchestrateur SHALL examiner les bancs pertinents autorisés, leur disponibilité observée et les restrictions applicables, motiver sa décision et poursuivre les voies utiles autorisées. Les preuves SHALL conserver leur portée et les protections CAB SHALL rester applicables.

#### Scenario: Échec local et banc LXC pertinent
- **WHEN** la session de codage ne dispose pas du service nécessaire et qu’un LXC pertinent est déclaré pour les tests
- **THEN** le pilote examine son autorisation et sa disponibilité, motive son choix et fait poursuivre la voie utile autorisée selon les protections CAB

#### Scenario: Restriction propre au Desktop
- **WHEN** une restriction sans installation ne concerne que le banc Desktop
- **THEN** le pilote ne l’étend pas au LXC sans autre source applicable et vérifie les autorisations du LXC

#### Scenario: Preuve limitée à son banc
- **WHEN** un test LXC réussit pour un critère d’intégration
- **THEN** sa preuve reste attachée au banc et au critère testés et ne qualifie pas automatiquement le profil Desktop

#### Scenario: Ressource non allouée ou état inconnu
- **WHEN** un banc est déclaré mais sa disponibilité ou son autorisation effective n’est pas établie
- **THEN** le pilote ne la suppose pas acquise et conserve les décisions et réservations applicables

### Requirement: Jobs d’atelier compatibles avec le groupe DevOps

Les jobs d’atelier SHALL accepter les répertoires 2770 détenus par le broker avec groupe parent qualifié et refuser les liens, propriétaires ou groupes non qualifiés et les droits accordés aux autres comptes. Les nouveaux reçus SHALL être créés en 0770. Les reçus privés historiques SHALL rester lisibles après contrôle de leur identité.

#### Scenario: Répertoire normalisé par DIU
- **WHEN** DIU applique 2770 au répertoire de jobs possédé par le broker et au groupe parent autorisé
- **THEN** l’atelier peut accéder aux jobs et les nouveaux reçus sont créés en 0770

#### Scenario: Lien ou autre compte autorisé
- **WHEN** un répertoire ou reçu est un lien, appartient à un propriétaire ou groupe non qualifié ou donne des droits aux autres comptes
- **THEN** le broker refuse avant lecture ou exécution et conserve les reçus

#### Scenario: Ancien reçu privé
- **WHEN** un reçu existant sûr est en 0600 et satisfait les contrôles d’identité
- **THEN** il reste consultable et son identité ne relance pas l’effet déjà enregistré

### Requirement: Mandat autonome explicite
CAB MUST lier un mandat initial au projet, change, RUN, SID et génération.
Le développeur et l’orchestrateur MUST résoudre les choix et décisions nécessaires
au change avant le démarrage du codage ; le mandat MUST conserver leurs décisions.
Un mandat avec décisions non résolues MUST NOT activer la réalisation autonome.
Dans son périmètre, le codeur MUST pouvoir réaliser, corriger et tester sans
validation intermédiaire de l’orchestrateur. Les contrôles mécaniques MUST rester actifs.

#### Scenario: Mission préparée
- **WHEN** un mandat valide couvre les chemins réservés et toutes les décisions sont résolues
- **THEN** plusieurs écritures et cycles de tests sont possibles sans décision intermédiaire

#### Scenario: Décision préalable absente
- **WHEN** un choix nécessaire reste indécis
- **THEN** le démarrage autonome est refusé avant toute écriture métier

### Requirement: Exceptions limitées et poursuite indépendante
Le codeur MUST solliciter l’orchestrateur seulement pour hors change, hors cadrage,
outil de développement nécessaire absent ou consultation de ressources web.
L’accord MUST être borné au besoin cohérent ; les travaux indépendants MUST continuer.
Une panne irrécupérable MUST être rapportée avec ses preuves sans inventer une autorisation.

#### Scenario: Échec de test ordinaire
- **WHEN** un essai échoue dans le périmètre
- **THEN** le codeur diagnostique et corrige sans demande d’approbation

### Requirement: Revue finale liée à la révision
Le codeur MUST soumettre résultat, critères, tests, preuves et limites en un dossier final.
L’orchestrateur MUST accepter ou demander des corrections regroupées. CAB MUST
lier l’acceptation à une empreinte des sources et preuves, puis la revérifier avant publication.
La télémétrie MUST distinguer opérations techniques et sollicitations décisionnelles.

#### Scenario: Correction après revue
- **WHEN** l’orchestrateur refuse le dossier final avec des corrections
- **THEN** la réalisation reprend sous le même mandat et une nouvelle soumission est requise

#### Scenario: Modification après acceptation
- **WHEN** une source couverte change après la revue
- **THEN** la publication est refusée jusqu’à une nouvelle revue de la révision réelle

### Requirement: Isolation et compatibilité de la délégation
CAB MUST protéger secrets, pairs, réservations et effets incertains. Une délégation
MUST NOT autoriser un shell hôte libre ou un accès web implicite. Les sessions historiques
MUST rester lisibles sans recevoir une délégation implicite. La reprise MUST conserver
identités, mandat et reçus sans rejouer une commande connue.

#### Scenario: Reprise après réponse perdue
- **WHEN** un reçu d’exécution existe
- **THEN** la même identité consulte son résultat sans relancer l’effet

### Requirement: Accès autonomes partagés par opération
Le profil de coordination autonome MUST acquérir les chemins nécessaires ensemble
avant chaque exécution. Les opérations incompatibles MUST attendre mécaniquement ;
les opérations disjointes MUST continuer. Une fin incertaine MUST conserver ses
protections. Une révision attendue devenue périmée MUST refuser l’effet.

#### Scenario: Deux codeurs sur un document partagé
- **WHEN** deux exécutions veulent modifier le même chemin
- **THEN** une seule démarre, l’autre attend sans validation intermédiaire du pilote

### Requirement: Reçus complets et refus actionnables
Une soumission MAY référencer les essais par leur requestId ; CAB MUST résoudre
leurs empreintes complètes depuis son registre. Toute empreinte fournie MUST être
comparée strictement. Les gardes de résultat, révision, couverture et revue finale
MUST rester inchangées. Un refus MUST exposer un motif fermé et l’index du test
lorsqu’il est connu, sans contenu sensible et sans rejouer d’essai.

#### Scenario: Empreinte tronquée
- **WHEN** une soumission fournit une empreinte divergente
- **THEN** elle est refusée avec receipt-digest-mismatch et l’index concerné

#### Scenario: Empreinte non recopiée par le LLM
- **WHEN** un test terminal connu est référencé sans empreinte fournie
- **THEN** CAB joint l’empreinte complète du reçu existant avant les validations habituelles

### Requirement: Intégrité des tâches d’une archive de RUN
CAB MUST vérifier les tâches du change archivé avant de présenter une clôture de codage valide, y compris quand le RUN a été importé. Il MUST conserver le reçu historique et les protections de l’import lorsque l’archive est incomplète.

#### Scenario: Clôture importée et archive incomplète
- **WHEN** un RUN importé a un état terminal mais une tâche de son archive reste ouverte
- **THEN** CAB signale la clôture à régulariser et conserve la preuve et les protections historiques

#### Scenario: Preuves manquantes et requalification
- **WHEN** un contrôle historique ne peut pas être confirmé
- **THEN** CAB distingue les résultats de la nouvelle qualification de ceux de la version historique

### Requirement: Qualification TED du déploiement local

Avant d'admettre une intervention TED, CAB SHALL établir que le projet est déployé sur l'hôte de la session, que sa version est celle des sources et que le compte effectif a les droits requis sur le périmètre. CAB SHALL identifier la correspondance des fichiers et qualifier leur restauration avant écriture.

#### Scenario: Prérequis manquant

- **WHEN** le déploiement, la version ou les droits ne peuvent pas être établis
- **THEN** CAB SHALL conserver le motif et suspendre le parcours TED. Toute poursuite dans un atelier exige une décision distincte

#### Scenario: Déploiement qualifié

- **WHEN** tous les prérequis sont établis
- **THEN** les modifications et essais TED portent sur le déploiement actif réservé sur l’hôte. CAB SHALL identifier son consommateur et vérifier la révision effectivement chargée

### Requirement: Restauration TED protégée

CAB SHALL lier les modifications TED à un état initial restaurable et contrôler la dérive avant la restauration ou le report. Une modification concurrente ou un effet indéterminé SHALL maintenir les protections des fichiers concernés.

#### Scenario: Essai ou revue en échec

- **WHEN** une modification TED est refusée par les contrôles ou la revue
- **THEN** les sources restent intactes et la restauration intervient si les empreintes établissent qu'elle peut être effectuée

#### Scenario: Dérive concurrente

- **WHEN** un fichier déployé a changé depuis le dernier état attesté
- **THEN** CAB suspend l'opération qui l'écraserait et indique le fichier concerné

#### Scenario: Report vers une source d’écriture isolée

- **WHEN** un déploiement TED distinct des sources dispose d’un diff revu, d’essais réussis et d’une racine d’écriture isolée
- **THEN** CAB MUST appliquer et vérifier le report dans cette racine et contrôler son identité, la révision qualifiée et les réservations actives.
- **AND** CAB MUST réutiliser cette racine pour la preuve de report exigée en publication.

### Requirement: Profil TED pour le catalogue actif de CAB

Le profil TED CAB MUST lire la version dans le manifeste officiel et réserver
les documents actifs exacts du catalogue sous habilitation administrative
liée au RUN. CAB MUST vérifier les empreintes des fichiers et de leur
projection, préserver une copie restaurable et utiliser son mécanisme de
publication atomique.

#### Scenario: Profil CAB correctement qualifié
- **WHEN** la version du manifeste, les sources et les révisions servies concordent
- **THEN** CAB admet les seuls documents prompt, index et référence commune énumérés dans l'habilitation.

#### Scenario: Projection ou empreinte divergente
- **WHEN** un document actif ou sa projection diffère de la version attendue
- **THEN** CAB refuse la poursuite et préserve le document divergent.

#### Scenario: Marqueur historique
- **WHEN** TED qualifie un déploiement de fichiers ordinaire et son marqueur numérique
- **THEN** les contrôles du parcours texte restent applicables.

### Requirement: Version initiale et preuves du déploiement TED

CAB MUST comparer la version effective du déploiement à la version des sources avant d’admettre TED. Après l’admission, les étapes de travail, restauration, essai, revue et report MUST contrôler les chemins et les empreintes des fichiers réservés indépendamment de la version de l’artefact installé.

#### Scenario: Artefact antérieur pendant le travail

- **WHEN** TED a qualifié le déploiement et les fichiers réservés correspondent à l’état attendu
- **THEN** la version de l’artefact installé ne bloque ni l’essai sur l’hôte ni le report des fichiers revus

#### Scenario: Version initiale divergente

- **WHEN** la version effective du déploiement diffère de celle des sources au prévol
- **THEN** CAB MUST refuser l’admission TED avant tout effet

#### Scenario: Répertoires parents traversables sans droit de lecture

- **WHEN** la lecture des fichiers du prévol traverse des répertoires accessibles par recherche sous l’UID du codeur
- **THEN** CAB MUST pouvoir ouvrir les fichiers admissibles sans exiger le droit de lister leurs répertoires parents, pour tout projet et profil concerné.
- **AND** CAB MUST conserver les contrôles d’accès au fichier, le refus des liens symboliques et les protections du report et des écritures réservées.

#### Scenario: Accès au candidat après le prévol

- **WHEN** une lecture, une édition réservée ou une restauration vise un fichier admissible à travers les mêmes parents
- **THEN** CAB MUST appliquer le lecteur commun et conserver les contrôles d’identité, d’accès, de lien, de réservation et d’empreinte.

### Requirement: Protocole commun de coordination CAB

Le protocole distribué et le mandat CAB MUST définir la coordination des
RUN, leurs responsabilités, leurs avis, les limites d’autorisation et les
preuves par phase. Les prompts MUST renvoyer à cette autorité commune. Un
avis, une reprise ou un document historique MUST préserver les garde-fous
et l’identité du RUN.

#### Scenario: Prompt direct ou piloté

- **WHEN** un prompt de session exige la coordination du projet et de ses dépendances
- **THEN** l’agent MUST appliquer le protocole CAB correspondant à l’identité de son RUN

### Requirement: Profil TED pour le runtime Python du paquet CAB

Le profil historique du paquet CAB MUST vérifier le manifeste, la version
des sources et les chemins cadrés du payload Python. CAB MUST attester
le contenu de référence avant de préparer la copie privée éditable.
La qualification de cette copie reste liée à son RUN et à sa révision.

#### Scenario: Paquet système en lecture seule

- **WHEN** la version du projet concorde et les modules cadrés correspondent au payload vérifié
- **THEN** TED admet le déploiement et réserve sa copie de travail sans modifier les permissions ni les fichiers installés

#### Scenario: Dérive du runtime de qualification

- **WHEN** le manifeste, le payload du paquet ou une partie de la copie diverge de l’état attesté
- **THEN** CAB refuse la poursuite et préserve le paquet installé

#### Scenario: Qualification et restitution de la copie

- **WHEN** le codeur qualifie une modification dans la copie privée
- **THEN** le test lit la copie en lecture seule et CAB lie le report à la preuve de cette révision et aux réservations source
- **AND** le nettoyage restitue l’atelier en préservant les empreintes utilisables à la clôture

#### Scenario: Version publiée et installation

- **WHEN** la source reportée a une nouvelle version publiée
- **THEN** la version effective du paquet reste celle attestée par son manifeste jusqu’à l’installation autorisée
- **AND** la vérification sur le paquet activé compare de nouveau la version et le payload installés

### Requirement: Profil TED pour le frontend du paquet CAB

Le profil historique de qualification du paquet CAB MUST accepter les
chemins frontend cadrés, seuls ou associés au runtime Python. Le manifeste,
les charges utiles installées et le build Web de référence MUST être
vérifiés. Le build privé MUST être lié à la même révision que le runtime.

#### Scenario: Modification mixte des Incidents

- **WHEN** la version installée correspond aux sources et les chemins cadrés concernent le frontend et l’API des incidents
- **THEN** TED admet une copie privée contenant les deux parties et les essais navigateur utilisent le build et le runtime du même candidat

#### Scenario: Divergence et restauration

- **WHEN** le build ou un fichier de la copie diverge de l’empreinte retenue
- **THEN** CAB refuse la poursuite et préserve le paquet installé
- **AND** la restauration et le report utilisent les preuves du RUN et les réservations applicables

#### Scenario: Mise à niveau du Web installé
- **WHEN** dpkg a extrait les fichiers Web du paquet CAB
- **THEN** CAB vérifie le contenu exact des fichiers déclarés à partir du manifeste, puis active atomiquement cette seule génération avec des répertoires root en 0755 et des fichiers root en 0644
- **AND** CAB refuse de remplacer le Web lorsque le contenu déclaré ne correspond pas au manifeste.

### Requirement: Prévisualisation et état de l’hôte sous TED

Le profil historique de qualification frontend MUST distinguer la
prévisualisation du candidat et le portail installé. L’aperçu MUST être
limité aux utilisateurs autorisés et lié à une recette réussie de la
révision affichée. CABU MUST attester séparément la mise en service générale.

#### Scenario: Rendu d’une recette disponible

- **WHEN** une recette navigateur produit un rendu du candidat courant et CAB en vérifie le reçu
- **THEN** la page de prévisualisation sur l’hôte montre ce rendu et sa version
- **AND** un rendu périmé ou nettoyé cesse d’être servi

#### Scenario: Prévol refusé

- **WHEN** le prévol refuse l’admission
- **THEN** CAB affiche le motif et indique que le portail installé continue à servir sa version effective

### Requirement: Candidat TED couvrant l’ensemble du projet

Pour les RUN ouverts sous le contrat historique TED, le profil `project-worktree` MUST qualifier le worktree privé préparé par CAB pour le RUN sur l’hôte du codeur. Le candidat MUST fournir toute l’arborescence projet admissible aux essais en lecture seule. Les écritures MUST suivre les réservations CAB et les autorisations du RUN, indépendamment du type de fichier et de sa présence dans une publication.

#### Scenario: Modifier des intégrations et d’autres sources sur l’hôte

- **WHEN** le worktree du RUN est vérifié et des chemins du projet sont cadrés
- **THEN** les commandes, skills, références, plugins, manifestes et autres sources sont accessibles dans le candidat
- **AND** les opérations d’écriture utilisent les chemins réservés, y compris les ajouts et suppressions autorisés

#### Scenario: Protéger les chemins du candidat

- **WHEN** le worktree est absent, substitué ou comporte une modification visible hors cadrage
- **THEN** CAB refuse la qualification de cet état et ne l’atteste pas pour le report

### Requirement: Preuves du candidat TED complet

Pour les RUN ouverts sous le contrat historique TED, CAB MUST rattacher les essais, la revue et le report à la même révision du worktree. Il MUST vérifier les empreintes des écritures avant d’attester le report. Une revue refusée MUST préserver le candidat isolé pour correction. La qualification MUST être réexaminée après toute variation qui affecte la preuve nécessaire à la publication.

#### Scenario: Revoir et reporter les fichiers validés

- **WHEN** les essais réussissent sur la révision du candidat et que les écritures cadrées sont constatées
- **THEN** CAB atteste le report dans le worktree d’écriture du RUN, qui fournit ensuite les sources au parcours Git

#### Scenario: Refuser un résultat périmé

- **WHEN** le candidat diverge après les essais ou la revue
- **THEN** CAB refuse d’utiliser la preuve antérieure pour le report ou la publication et demande une preuve sur la révision courante

#### Scenario: Reprendre une correction après un refus

- **WHEN** la revue refuse le candidat
- **THEN** le worktree reste isolé et les sources communes restent protégées
- **AND** l’autorité du RUN peut reprendre la qualification après correction et contrôle de la révision

### Requirement: Vérification TED de la révision active

Pour un nouveau RUN TED, CAB MUST lier la preuve d’écriture à une révision
observée dans le consommateur réel de l’hôte. Le prévol MUST identifier la
cible, les chemins, la réservation et la restauration. Le reçu MUST
indiquer où et sur quelle révision l’essai fonctionnel s’est exécuté.

#### Scenario: Consommateur actif vérifié

- **WHEN** les fichiers du déploiement ont été modifiés sur l’hôte
- **THEN** CAB MUST vérifier que le consommateur actif charge cette révision et exécuter ou attester les essais sur ce consommateur
- **AND** les fichiers du projet source MUST garder leurs empreintes antérieures jusqu’au report autorisé

#### Scenario: Essai ou effet non vérifié

- **WHEN** l’essai échoue, porte sur un autre consommateur, utilise une révision périmée ou reste indéterminé
- **THEN** CAB MUST refuser le report et maintenir les protections de l’effet
- **AND** CAB MUST vérifier la restauration du déploiement et du service lorsqu’elle est admissible

#### Scenario: Déploiement Web généré admissible

- **WHEN** la cible active sert des ressources Web générées et qu’un adaptateur de l’hôte déclare leur construction isolée, leur activation et leur restauration
- **THEN** CAB MUST vérifier les droits, la version, les préimages, le consommateur et la réservation avant toute écriture
- **AND** CAB MUST admettre la cible sur le même contrat pour tout projet, session ou change autorisé
- **AND** l’atelier MUST servir à construire les ressources et la recette MUST viser le service actif

#### Scenario: Génération construite et publiée

- **WHEN** l’adaptateur construit les ressources pour une révision source qualifiée
- **THEN** CAB MUST publier atomiquement les seuls fichiers générés vérifiés avec une restauration possible
- **AND** CAB MUST vérifier la révision des ressources effectivement servies et l’identité du consommateur pendant la recette
- **AND** CAB MUST réserver le report de la source à la même révision, toujours chargée et revue

#### Scenario: Adaptateur ou effet non vérifiable

- **WHEN** la configuration de l’adaptateur, la révision active ou son état de restauration ne peut pas être vérifié
- **THEN** CAB MUST déclarer le prérequis ou l’effet précis et suspendre TED
- **AND** CAB MUST conserver les protections en cas de dérive ou d’effet indéterminé
- **AND** CAB MUST NOT proposer un repli à la place du parcours TED actif

#### Scenario: Entrées Web publiques à lecture restreinte

- **WHEN** des entrées Web explicitement déclarées par un adaptateur autorisé sont accessibles au propriétaire du projet et protégées contre la lecture directe par le compte du RUN
- **THEN** CAB MUST copier les seules entrées publiques déclarées sous une identité non privilégiée autorisée à les lire
- **AND** CAB MUST préserver les permissions et les octets des fichiers source
- **AND** la construction MUST rester isolée sous l’identité du RUN
- **AND** CAB MUST refuser les liens, fichiers privés, chemins sortants et types de fichiers spéciaux avant de qualifier le déploiement

#### Scenario: Nouveau prévol après correction du refus

- **WHEN** le prévol d’un déploiement Web actif est refusé avant toute opération et que la cause est corrigée
- **THEN** CAB MUST conserver le reçu du refus initial et autoriser un nouveau prévol du même RUN sur le même périmètre qualifié
- **AND** CAB MUST protéger toute réservation, écriture active ou effet non résolu

### Requirement: Autorisation des fichiers du paquet actif CAB

CAB MUST borner l’édition des fichiers Python installés à une autorisation
administrative liée au RUN, à sa génération, aux chemins et aux empreintes
finales. CAB MUST contrôler l’installation de référence et les préimages
avant édition. Le témoin du portail MUST couvrir les chemins autorisés.

#### Scenario: Autorisation ou preuve divergente

- **WHEN** la correspondance, le contenu approuvé ou le consommateur actif diverge
- **THEN** CAB MUST bloquer l’écriture ou le report concerné et préserver les autres fichiers

#### Scenario: Fichier du propriétaire du projet

- **WHEN** le codeur peut lire et écrire le fichier et traverser et écrire son répertoire, et que le fichier appartient au propriétaire non privilégié du projet
- **THEN** CAB MUST utiliser ce propriétaire pour les opérations source du prévol et du report
- **AND** CAB MUST préserver le propriétaire, le mode, les réservations et les contrôles d’empreinte

#### Scenario: Droits ou identité inadmissibles

- **WHEN** la délégation exige des droits absents ou ne correspond pas au propriétaire admissible
- **THEN** CAB MUST refuser l’opération sans modifier les droits ni donner une capacité supplémentaire au codeur

#### Scenario: Reprise d’un refus de droits du prévol du paquet actif

- **WHEN** le même RUN reprend après un refus de droits, avant toute opération de codage et sans effet ou réservation en cours
- **THEN** CAB MUST conserver le refus initial et permettre un nouveau prévol sur les mêmes chemins et empreintes finales explicitement approuvés
- **AND** si le paquet a changé, CAB MUST vérifier de nouveau son manifeste et ses préimages et exiger une nouvelle autorisation administrative sur ce même périmètre
- **AND** CAB MUST refuser une empreinte, une identité ou un chemin qui diverge de l’autorisation conservée

### Requirement: Provenance vérifiable de l’adaptateur Web TED

CAB MUST privilégier un adaptateur explicitement déclaré par l’hôte. Un
adaptateur intégré lié à un paquet installé MUST être résolu à partir d’une
installation vérifiée et d’une livraison vérifiée identifiant sans ambiguïté
le projet, la version et l’empreinte du même paquet. CAB MUST appliquer
cette règle quel que soit le déclenchement autorisé de l’installation,
et conserver les contrôles de la cible active et de la restauration.

#### Scenario: Installation vérifiée par un parcours autorisé

- **GIVEN** le paquet de la version active est installé avec une empreinte vérifiée
- **AND** une livraison vérifiée de ce même paquet identifie un seul projet
- **WHEN** le projet correspondant demande un prévol TED
- **THEN** CAB MUST résoudre son adaptateur intégré et vérifier le déploiement actif

#### Scenario: Rattachement insuffisant ou divergent

- **WHEN** l’installation ne peut pas être vérifiée ou la preuve de livraison est absente, étrangère ou ambiguë
- **THEN** CAB MUST indiquer le prérequis précis qui manque ou diverge et suspendre TED avant toute écriture

### Requirement: Qualification TED avec migration réversible

CAB MUST vérifier la cible et la restauration avant une migration sous TED. Le Web, le runtime, le schéma et la recette MUST être attestés par un même reçu avant report. CAB MUST prendre en charge les migrations PostgreSQL additives et réversibles.

#### Scenario: Qualification de la révision mixte

- **GIVEN** la version du projet correspond à celle du service actif et l’adaptateur a attesté le point de restauration de la cible
- **WHEN** la révision contenant le build Web, le runtime et la migration additive est mise en service
- **THEN** CAB MUST vérifier les trois composants et les résultats métier sur le consommateur qui utilise cette révision
- **AND** la revue et le report MUST vérifier de nouveau la même révision active.

#### Scenario: Prévol incomplet

- **WHEN** la cible PostgreSQL, la procédure inverse ou la protection des écritures affectées ne peut pas être vérifiée
- **THEN** CAB MUST suspendre TED avant toute mutation et indiquer le prérequis manquant.

#### Scenario: Échec de recette et retour arrière

- **WHEN** un échec connu impose le retour à l’état initial
- **THEN** CAB MUST vérifier la restauration des trois composants et la préservation des données préexistantes avant de libérer la cible
- **AND** la restauration MUST se limiter au périmètre autorisé de la migration.

#### Scenario: Interruption ou dérive pendant un effet

- **WHEN** la bascule est interrompue ou un composant actif diverge de l’intention durable
- **THEN** CAB MUST conserver la protection et refuser le report
- **AND** la reprise MUST partir de l’état observé de la même opération, sans réexécuter un effet indéterminé.

#### Scenario: Portail Web sans migration

- **WHEN** un changement qualifie un portail dont seul le build Web évolue
- **THEN** le profil Web statique MUST conserver son prévol et son mode de restauration.

#### Scenario: Renouveler un prévol inutilisé après mise à jour de la cible

- **GIVEN** le RUN possède un prévol Web actif et inutilisé, et une version plus récente du même consommateur est vérifiée
- **WHEN** la source correspond à cette version et le RUN demande le réalignement sous ses réservations et avec l’empreinte du reçu antérieur
- **THEN** CAB MUST vérifier à nouveau le candidat, la cible et le point de restauration selon le même profil, y compris le runtime et le schéma pour PostgreSQL
- **AND** CAB MUST conserver le reçu antérieur sans rejouer d’effet sur l’hôte
- **AND** CAB MUST refuser le renouvellement après une édition TED, une qualification ou une bascule, ou si la cible ou la preuve divergent.

#### Scenario: Monter le candidat renouvelé dans l’atelier du RUN

- **GIVEN** CAB a créé un candidat de renouvellement sous un nom attesté dans l’atelier privé du RUN
- **WHEN** la recette du prévol demande ce candidat
- **THEN** CAB MUST le monter en lecture seule comme le candidat initial
- **AND** CAB MUST refuser un chemin non canonique, un lien symbolique ou un répertoire au nom différent dans ce périmètre.

### Requirement: Plans TED PostgreSQL successifs sur une même cible

Au prévol, CAB MUST vérifier l’état PostgreSQL et le runtime réellement utilisés par le consommateur et la capacité de restauration de la cible, indépendamment de la dernière migration accomplie. Avant tout effet, l’adaptateur MUST vérifier un plan administratif déclaratif lié au projet, au RUN, à la génération, aux empreintes exactes des fichiers, aux objets SQL concernés et à leur inverse.

#### Scenario: Nouveau plan après une migration terminée

- **GIVEN** la première opération a été confirmée et sa cible libérée
- **WHEN** une seconde opération présente un plan additif autorisé pour la même cible
- **THEN** CAB MUST observer l’état courant, préparer et appliquer le second plan au schéma actif, puis vérifier le témoin et la projection Electric concernés.

#### Scenario: Plan divergent ou restauration non admissible

- **WHEN** le plan, son identité ou ses empreintes divergent, ou son inverse perdrait des données
- **THEN** CAB MUST refuser l’effet concerné et restituer un motif exploitable sans révéler le contenu du plan.
- **AND** CAB MUST conserver la protection d’une opération dont l’effet ou la restauration reste à réconcilier.

#### Scenario: Publication Electric d’une projection reconstruisible

- **GIVEN** une table PostgreSQL métier contient la source des champs à diffuser
- **WHEN** un plan administratif crée une table de projection reconstruisible réservée aux champs publics
- **THEN** CAB MUST inscrire la projection dans Electric avec l’identité de réplication intégrale et les droits de lecture des seules colonnes du plan
- **AND** la table métier conserve sa publication, son identité de réplication et ses droits initiaux.

#### Scenario: Retour après alimentation d’une projection reconstruisible

- **GIVEN** le plan désigne explicitement la projection et, le cas échéant, les nouvelles colonnes dont les valeurs sont reconstruisibles
- **WHEN** CAB vérifie et réalise le retour arrière, y compris après interruption sur le même reçu
- **THEN** CAB MUST retirer la projection, sa publication et les colonnes déclarées, y compris après remplissage
- **AND** CAB MUST conserver les données métier et refuser le retour si un autre objet ajouté contient des valeurs ou si le schéma à inverser diverge du plan.

### Requirement: Attribution des écarts du paquet actif à un report TED

CAB MUST distinguer le paquet conforme au manifeste, la génération active attribuable à un report TED vérifié et la dérive non attribuable. Cette attribution MUST utiliser la version, le manifeste de référence, un reçu de report du même projet et les empreintes des charges utiles observées. Lorsqu'un adaptateur avec état est concerné, CAB MUST vérifier aussi la génération du consommateur et les composantes attestées. L'attribution seule MUST NOT autoriser une nouvelle écriture sur le paquet.

#### Scenario: Génération active déjà reportée

- **WHEN** les charges utiles actives divergent du manifeste et correspondent intégralement à un report TED attesté du même déploiement
- **THEN** CAB identifie la génération reportée en attente de paquet et suspend le nouveau prévol avant écriture

#### Scenario: Dérive non attribuable

- **WHEN** le reçu manque ou la version, le manifeste, les charges utiles ou une preuve de l'adaptateur divergent
- **THEN** CAB conserve le refus d'intégrité et préserve le déploiement actif

#### Scenario: Paquet réconcilié

- **WHEN** CABU vérifie l'installation d'un paquet portant les sources reportées et l'alignement avec son manifeste
- **THEN** CAB réévalue le prévol du RUN initial selon ses contrôles ordinaires

### Requirement: Qualification TED mixte sans migration PostgreSQL

CAB MUST permettre à un plan TED approuvé de qualifier conjointement le Web et le runtime Python sous un schéma PostgreSQL identique. Ce plan MUST exiger les mêmes protections de cible, de provenance, de réservation, de recette, de revue et de report que le parcours mixte avec migration.

#### Scenario: Appliquer une révision Web et Python sous schéma stable

- **GIVEN** le plan approuvé référence les fichiers de la révision et déclare une migration absente et des opérations vides
- **WHEN** la révision Web et Python est appliquée
- **THEN** CAB MUST attester le changement de runtime et le maintien de la même empreinte PostgreSQL, sans modifier la base pour la bascule
- **AND** CAB MUST vérifier ces empreintes avec les ressources Web et les essais sur le consommateur actif avant le report

#### Scenario: Restaurer après un échec connu

- **WHEN** l’opération sans migration doit être restaurée
- **THEN** CAB MUST prouver le retour au Web et au runtime initiaux ainsi que la stabilité du schéma
- **AND** CAB MUST conserver la protection si un effet reste indéterminé ou si une empreinte diverge

#### Scenario: Refuser un plan contradictoire

- **WHEN** un plan sans migration contient un fichier de migration, déclare une opération PostgreSQL ou ne change pas le runtime attendu
- **THEN** CAB MUST le refuser avant la bascule

### Requirement: Extension du prévol TED d’un RUN avec un lot de modèles publics
CAB MUST renouveler le prévol Web du même RUN sur une cible mise à jour et vérifiée, avant bascule ou après une restauration attestée. CAB MUST vérifier le reçu, la version, les réservations et les préimages. Il MUST transférer les éditions uniquement si leur préimage et leurs octets concordent. Toute divergence MUST entraîner un refus. CAB MUST préserver les preuves antérieures.

#### Scenario: Renouveler le candidat après activation d’un correctif moteur
- **WHEN** la cible a été mise à jour et que le RUN présente le reçu de prévol précédent, sans effet actif ni indéterminé
- **THEN** CAB crée un candidat séparé qui contient les fichiers supplémentaires cadrés et les éditions vérifiées
- **AND** CAB ne remplace le prévol précédent qu’après vérification du candidat et de son point de restauration

#### Scenario: Attester et restaurer le lot de modèles publics
- **WHEN** le RUN qualifie un lot de modèles publics avec une révision Web et Python
- **THEN** CAB vérifie les chemins et les empreintes des modèles, puis inclut le lot dans la preuve de révision Web et de report
- **AND** le portail sert le contenu du lot via une API authentifiée
- **AND** la restauration Web restitue les modèles initiaux et le plan sans migration préserve l’empreinte PostgreSQL

#### Scenario: Renouveler le prévol après une restauration attestée
- **WHEN** la révision Web a été restaurée et le service installé correspond à un paquet vérifié plus récent
- **THEN** CAB MUST vérifier le reçu de restauration, les baux, les préimages et la concordance des empreintes
- **AND** CAB MUST ouvrir un nouveau candidat du même RUN et exiger de nouvelles preuves
- **AND** CAB MUST conserver les fichiers candidats ajoutés dans l’atelier sans les laisser sur le service restauré

#### Scenario: Reprendre une restauration confirmée par le contrôleur
- **WHEN** le reçu du contrôleur confirme le retour au runtime et au schéma initiaux et que CAB n’a pas encore enregistré la fin
- **THEN** CAB MUST rapprocher l’opération et son journal avant de renouveler le prévol
- **AND** CAB MUST refuser la reprise si l’effet est indéterminé ou si une empreinte diverge.

### Requirement: Préparation et preuve automatique du déploiement TED

Pour chaque profil TED, CAB MUST utiliser les droits autorisés, les réservations et les empreintes du RUN pour préparer les effets de son adaptateur. Les composants et la restauration de la cible MUST être vérifiables.

#### Scenario: Candidat géré par un contrôleur hôte

- **WHEN** un adaptateur demande un plan déclaratif pour le candidat TED cadré
- **THEN** CAB MUST déduire ce plan du mandat et de la révision préparée, et le contrôleur MUST vérifier la portée, les empreintes et les opérations admises.

#### Scenario: Témoins du service actif

- **WHEN** le candidat est mis en service
- **THEN** CAB MUST confirmer la révision chargée et les composants déclarés sur le consommateur réel.
- **AND** CAB MUST admettre la revue TED sur preuve technique suffisante sans rendre une action navigateur obligatoire.

#### Scenario: Reprise d’une préparation refusée avant la bascule

- **WHEN** le RUN possède un candidat préservé, aucune émission de bascule n’est observée et la même cible a été mise à jour
- **THEN** CAB MUST pouvoir préparer de nouveau le candidat après vérification de la cible, du contrôleur et des préimages dans le même RUN.
- **AND** CAB MUST conserver la trace de la préparation précédente.

### Requirement: Compléter un prévol Web TED avant tout effet

CAB MUST permettre à l’autorité du RUN de compléter un prévol Web TED actif et inutilisé avec des fichiers déjà cadrés, avec ou sans ajout d’un contrôleur d’état admissible. À version et déploiement identiques, CAB MUST utiliser la validation initiale du périmètre et MUST NOT demander de nouvel accord au développeur.

#### Scenario: Prévol initial incomplet

- **GIVEN** un prévol Web actif protège une cible vérifiée et aucune opération du change n’a commencé
- **WHEN** l’autorité du RUN présente l’empreinte du prévol et les chemins cadrés manquants
- **THEN** CAB MUST qualifier un candidat séparé, vérifier le consommateur, les préimages et le point de restauration, puis enregistrer le nouveau reçu sur le même RUN
- **AND** CAB MUST préserver le reçu précédent et le déploiement en service.

#### Scenario: Ajouter le runtime au Web

- **WHEN** le périmètre existant inclut un runtime et le contrôleur d’état vérifié correspond au même déploiement
- **THEN** CAB MUST permettre de réunir le Web et le runtime dans ce nouveau prévol sans nouvelle autorisation du développeur.

#### Scenario: Refus et reprise idempotente

- **WHEN** l’empreinte est périmée, une édition ou une opération a commencé, un candidat de bascule existe, un effet est indéterminé ou un chemin sort du cadrage
- **THEN** CAB MUST refuser l’amendement et préserver le prévol existant
- **AND** une demande identique déjà admise MUST restituer son reçu et un identifiant utilisé pour une intention différente MUST être refusé.

### Requirement: Qualification de l’amendement TED dans l’atelier

Le moteur TED MUST employer le format de chemin privé déjà admis par
l’atelier pour le candidat d’un amendement de prévol. L’amendement MUST
conserver le confinement de l’atelier.

#### Scenario: Construire le candidat amendé dans l’atelier du RUN

- **GIVEN** un amendement TED Web admissible prépare un candidat isolé
- **WHEN** CAB qualifie ce candidat dans l’atelier du RUN
- **THEN** le chemin MUST suivre le même format de renouvellement que le candidat d’un prévol renouvelé
- **AND** CAB MUST continuer à refuser les autres chemins privés hors du format admis.

### Requirement: Reprendre un plan PostgreSQL TED dont une ressource manque au cadrage

Lorsque la migration PostgreSQL additive et réversible est déjà cadrée et éditée dans un candidat TED Web actif, CAB MUST permettre à l’autorité native habilitée du RUN d’ajouter les seules ressources PostgreSQL dérivées du plan avec une autorisation explicite. CAB MUST effectuer le contrôle avant la préparation de la bascule et conserver le RUN, le candidat, les mandats et les preuves déjà acquises.

#### Scenario: Amendement avant application

- **GIVEN** la migration et l’empreinte du candidat sont vérifiées, et aucune opération du change ni effet de déploiement n’est émis
- **WHEN** la demande autorisée fournit le plan et l’empreinte courante
- **THEN** CAB MUST ajouter les clés manquantes de façon atomique et produire un reçu
- **AND** la réservation de ces clés reste soumise aux contrôles de concurrence du RUN

#### Scenario: Réponse perdue ou effet protégé

- **WHEN** une demande déjà admise est présentée avec la même identité et la même intention
- **THEN** CAB MUST restituer son reçu sans ajouter de nouveau droit
- **AND** une intention divergente, une empreinte périmée ou un effet émis ou incertain MUST laisser le cadrage intact

### Requirement: Requalifier un report TED avant publication

CAB MUST permettre à l’autorité du RUN de reprendre un report TED attesté avant toute publication, à version identique ou après mise à jour CAB attestée. Le RUN, la provenance, le reçu antérieur et les données acquises MUST être conservés.

#### Scenario: Nouvel écart après report

- **GIVEN** un report réussi et des fichiers de travail qui correspondent à leurs empreintes attestées
- **WHEN** la demande autorisée fournit une identité stable et l’empreinte du report
- **THEN** CAB MUST préparer un nouveau candidat privé avec une référence vérifiée
- **AND** CAB MUST exiger la qualification de la nouvelle révision avant publication

#### Scenario: Reprise après mise à jour du moteur

- **WHEN** la preuve de report est antérieure au paquet CAB actif
- **THEN** CAB MUST comparer le Web de la nouvelle base, préserver le schéma acquis et réintégrer les fichiers reportés
- **AND** une migration déjà enregistrée MUST seulement être vérifiée et conservée comme fichier de runtime

#### Scenario: Effet protégé et réponse perdue

- **WHEN** le déploiement ou les fichiers divergent, une publication est émise ou un effet est indéterminé
- **THEN** CAB MUST refuser l’amendement
- **AND** une demande identique déjà admise MUST restituer son reçu.

#### Scenario: Plusieurs reports attestés du même RUN

- **WHEN** la nouvelle base correspond à une empreinte d’un report antérieur dans la chaîne vérifiée du même RUN
- **THEN** CAB MUST réintégrer la dernière version reportée sans invalider les reçus intermédiaires

#### Scenario: Avance de la branche et fusion vérifiée

- **WHEN** CAB a réconcilié le worktree et prouvé les empreintes avant et après fusion du fichier reporté
- **THEN** CAB MUST accepter le fichier fusionné si le paquet actif correspond à la base Git qui a servi à la fusion
- **AND** CAB MUST conserver la protection si le reçu manque ou si l’une des empreintes diverge

### Requirement: Reprise des écritures expirées d’une revue TED reportée

CAB MUST admettre la preuve de fusion d’un worktree privé lors d’une revue TED dont le report reste attesté. Le contrôle des écritures expirées et de l’avance commune MUST conserver les protections de fusion, de concurrence et d’effets indéterminés.

#### Scenario: Avance Git après report TED

- **GIVEN** une revue TED attestée sans publication engagée
- **WHEN** la branche avance sur un chemin dont la réservation a expiré
- **THEN** CAB MUST pouvoir prouver et rapprocher les écritures du même RUN avant une nouvelle qualification.

#### Scenario: Reçu manquant

- **WHEN** l’état du report ou son empreinte ne correspond pas au reçu
- **THEN** CAB MUST garder la reprise protégée.

### Requirement: Reprendre une génération TED active après avance de version avant report

CAB MUST permettre au même RUN de requalifier le Web et le runtime CAB actifs avant report après une mise à jour CABU attestée, si le schéma est inchangé. CAB MUST vérifier l’ancienne opération, la nouvelle base et les préimages des sources.

#### Scenario: Préserver les générations et les points de restauration

- **WHEN** la bascule antérieure et son point de restauration sont attestés et la nouvelle base CABU est conforme
- **THEN** CAB conserve les reçus et le point antérieurs et reconstruit un candidat avec les mêmes octets édités
- **AND** CAB utilise un point distinct pour la nouvelle bascule avant report et publication

#### Scenario: Réponse perdue ou effet protégé

- **WHEN** la même demande revient après une réponse perdue
- **THEN** CAB retrouve l’intention et le même reçu sans réémettre l’ancien effet
- **AND** CAB refuse toute reprise sur une ancienne opération incertaine, une migration ou une empreinte divergente

### Requirement: Reprendre une migration TED appliquée avant report après CABU

CAB MUST préserver les reçus, fichiers et points de restauration d’une migration TED PostgreSQL additive, attestée appliquée avant report, pendant une installation CABU compatible avec le schéma acquis. CAB MUST réintégrer la migration dans le nouveau candidat du même RUN et vérifier son inscription dans le registre Django.

#### Scenario: Reprendre après installation sous schéma acquis

- **WHEN** la nouvelle installation correspond au paquet attesté et les preuves de la migration, du schéma et des préimages concordent
- **THEN** CAB conserve les données et le point de restauration antérieur, et sépare le nouveau point
- **AND** CAB vérifie la migration acquise en lecture seule sans rejouer le DDL

#### Scenario: Protéger une reprise divergente ou incertaine

- **WHEN** la preuve, l’inscription Django, le schéma ou le fichier diffère de la révision attestée, ou qu’une opération reste indéterminée
- **THEN** CAB refuse la reprise et conserve les données et reçus existants

### Requirement: Reprendre une restauration TED après perte de l’atelier

CAB MUST conserver sous l’identité de la génération Web les sources cadrées du candidat qui ont été qualifiées, avant toute bascule. CAB MUST lier cette copie à l’intention du point de restauration, vérifier les octets et préserver les points antérieurs.

#### Scenario: Restauration confirmée après redémarrage

- **GIVEN** la génération Web active dispose d’une copie durable de ses sources qualifiées
- **WHEN** l’atelier disparaît après redémarrage et la restauration est demandée ou en cours de confirmation
- **THEN** CAB MUST relire la copie attestée et le reçu du contrôleur sous le même identifiant
- **AND** CAB MUST confirmer un effet de restauration acquis sans le rejouer

#### Scenario: Preuves indisponibles ou divergentes

- **WHEN** le candidat manque et sa copie attestée est indisponible ou divergente, ou que le point et le reçu sont incompatibles
- **THEN** CAB MUST refuser la reprise en préservant les preuves existantes

#### Scenario: Candidat encore présent

- **WHEN** l’atelier est toujours présent
- **THEN** CAB MUST appliquer les contrôles de dérive existants sur les sources du candidat

### Requirement: Renouvellement à version constante d’un candidat Web restauré

CAB MUST permettre de renouveler un candidat Web TED à version constante sur le même RUN si la restauration est confirmée, le paquet et le consommateur concordent et les chemins cadrés sont toujours admissibles.

#### Scenario: Renouveler après une restauration sur la même version installée

- **WHEN** la restauration TED Web est attestée et le RUN en cours possède les réservations du déploiement
- **THEN** CAB MUST vérifier que le consommateur et les préimages correspondent à la révision restaurée
- **AND** CAB MUST préserver l’ancien reçu et les éditions vérifiées dans un candidat distinct
- **AND** CAB MUST exiger une nouvelle construction et des preuves de la nouvelle génération avant son report

#### Scenario: Protéger une restauration incomplète

- **WHEN** le reçu n’est pas confirmé, le consommateur diverge ou des effets sont indéterminés
- **THEN** CAB MUST refuser le renouvellement à version constante

### Requirement: Préparation concurrente des candidats TED Web

CAB MUST permettre à plusieurs RUN autorisés pour la même cible `active-web` de préparer et tester chacun une révision privée lorsqu’ils choisissent le parcours concurrent. Le parcours MUST couvrir le Web et le runtime CAB sous schéma stable. La préparation privée MUST NOT conférer un droit d’écriture sur le déploiement actif.

#### Scenario: Préparer deux candidats pour la même cible

- **GIVEN** deux RUN disposent chacun d’un atelier et de sources cadrées
- **WHEN** ils demandent un prévol concurrent pour le même portail
- **THEN** CAB MUST permettre la préparation et les essais sur chaque révision privée même si le portail est réservé par un autre RUN
- **AND** CAB MUST distinguer la preuve du candidat et la preuve du consommateur actif

#### Scenario: Exécuter un test du candidat privé

- **WHEN** CAB admet un test sur la révision privée d’un candidat préparé
- **THEN** CAB MUST fixer lui-même la cible et l’empreinte de l’essai, puis permettre son lancement sans réservation du portail
- **AND** CAB MUST vérifier l’empreinte à l’exécution et distinguer le reçu privé d’un reçu sur le service actif
- **AND** CAB MUST refuser l’exécution si le candidat a changé ou n’est plus privé

#### Scenario: Le déploiement avance pendant l’attente

- **WHEN** une autre génération a été attestée avant la bascule du candidat
- **THEN** CAB MUST vérifier une base source qui reproduit la génération active et reprendre les éditions dont les préimages concordent
- **AND** CAB MUST exiger une nouvelle qualification pour une révision modifiée et refuser tout conflit avant l’émission de la bascule

#### Scenario: Un plan modifie le schéma

- **WHEN** un plan concurrent tente de modifier le schéma PostgreSQL
- **THEN** CAB MUST refuser l’opération avant tout effet sur le déploiement

### Requirement: Clôture d’une recette TED privée

CAB MUST permettre à un RUN direct de recette TED privée déclaré dès son admission de qualifier un candidat et de se terminer en `TERMINÉ` avec un rapport canonique et une archive de session. La clôture MUST être fondée sur les reçus de la révision privée et sur la restitution de l’atelier.

#### Scenario: Terminer la qualification d’un candidat privé

- **GIVEN** le RUN est cadré pour une recette privée avec des contrôles locaux couvrant ses critères
- **WHEN** les contrôles réussissent sur le même candidat et l’atelier est restitué
- **THEN** CAB MUST sceller les preuves, générer le rapport par RUN et archiver la session après la clôture native
- **AND** le portail actif MUST rester en service sur sa révision en cours et CAB MUST NOT exiger de report source ni de change OpenSpec fictif

#### Scenario: Refuser une preuve devenue périmée

- **WHEN** le candidat, les sources, la politique ou les reçus applicables divergent avant la clôture
- **THEN** CAB MUST empêcher le scellement ou la clôture et conserver les preuves antérieures

### Requirement: Renouveler un prévol Web TED inutilisé à version identique

CAB MUST permettre à l’autorité du RUN de renouveler un prévol Web TED inutilisé sur une génération différente à version et marqueur identiques. CAB MUST utiliser le reçu courant, les réservations de la cible, les mêmes chemins et le même adaptateur.

#### Scenario: Renouveler le prévol d’une génération vérifiée

- **WHEN** la génération active a changé, le build de référence reproduit les ressources observées sur le consommateur actif et les préimages cadrées concordent
- **AND** les empreintes du runtime et du schéma contrôlés restent identiques le cas échéant
- **THEN** CAB enregistre un nouveau candidat et un nouveau prévol pour le même RUN
- **AND** CAB conserve le reçu précédent et ne modifie pas le déploiement pendant le renouvellement

#### Scenario: Protéger le prévol contre une divergence ou des effets existants

- **WHEN** la génération ou sa provenance diverge, le reçu est périmé, une édition ou une opération a commencé, ou un effet est indéterminé
- **THEN** CAB refuse le renouvellement et conserve le prévol existant

### Requirement: Reprendre un index PENDING dans la même session pour livrer

CAB MUST permettre à un RUN direct de livraison de préparer son worktree à partir de l’index PENDING du même change et de la même session après la clôture bloquée du RUN de développement. CAB MUST conserver l’identité de l’index et la provenance des écritures.

#### Scenario: Reprendre les écritures qualifiées

- **WHEN** la base Git concorde et que l’index ne contient aucune entrée indexée, réservation active ou effet Git
- **AND** les fichiers du projet correspondent aux empreintes des écritures attestées
- **THEN** CAB prépare le worktree et relève les empreintes des copies correspondantes en conservant les preuves originales

#### Scenario: Protéger les écritures et les effets

- **WHEN** la session, le RUN source, la base Git, le périmètre ou une empreinte diverge, ou qu’un effet Git existe
- **THEN** CAB refuse la reprise sans remplacer l’index ni les sources

#### Scenario: Transférer un worktree existant avec son index

- **GIVEN** le RUN clôturé en état bloqué possède déjà le worktree de l’index PENDING
- **WHEN** le RUN de reprise déjà admis demande la préparation et que le reçu de clôture, la base Git, le worktree et les empreintes des écritures concordent
- **THEN** CAB MUST transférer l’index et le worktree dans une seule transaction, sans nouvelle copie, nouveau RUN ou réécriture des sources
- **AND** CAB MUST conserver l’identité et les preuves du prédécesseur et retourner le même rattachement après une réponse perdue

### Requirement: Consentement à une génération TED Web partagée

CAB MUST permettre à plusieurs RUNs TED autorisés de faire qualifier leurs contributions Web sur une même génération active. Le choix du parcours MUST être explicite et lié au RUN, à la cible et à la révision privée qualifiée. Une modification du runtime ou du schéma MUST refuser l’admission à ce parcours avant effet.

#### Scenario: Associer deux candidats qualifiés

- **GIVEN** deux RUNs ont choisi le mode partagé et disposent chacun d’une révision Web privée qualifiée
- **WHEN** CAB admet leurs contributions compatibles sur une génération commune
- **THEN** CAB MUST préserver l’identité, les chemins autorisés et les preuves privées de chaque RUN
- **AND** CAB MUST permettre à chacun de qualifier son périmètre sur la même génération du portail actif

### Requirement: Corriger une racine d’atelier dans le RUN admis

CAB MUST vérifier les racines d’outils déclarées avant la création du RUN. Après un refus d’atelier antérieur au dispatch, CAB MUST permettre de remplacer une racine déclarée par sa cible canonique sur le même RUN et sa même génération. Le moteur MUST conserver les écritures et les reçus précédents, exiger un cadrage concordant et protéger les effets déjà émis ou incertains.

#### Scenario: Reprendre après un refus de racine non canonique

- **GIVEN** un RUN existe avec une racine non canonique et les contrôles concernés ont été refusés avant dispatch
- **WHEN** la connexion native autorisée fournit la cible canonique et le digest de cadrage courant
- **THEN** CAB MUST enregistrer la correction dans le même RUN et permettre de qualifier la nouvelle tentative
- **AND** la répétition de la même demande MUST retourner le même reçu, tandis qu’un effet émis ou incertain MUST suspendre la correction
