# Contrat commun de coordination des sessions

Version : 1.8

Cette référence est distribuée avec le protocole CAB. Elle accompagne les
prompts de codage. Sa lecture n'importe ni SCM,
ni sa CI/CD, ni une autorisation de pilotage, d'installation ou de message.

## CAB obligatoire pour les sept prompts de codage

SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP utilisent systématiquement CAB sur
tous les projets. SCM/CISM/ISM suivent le profil direct ; SCMP/CISMP/ISMP et
leur codeur ACSP suivent le profil piloté autonome. `PROTOCOLE_PILOTAGE` désigne
CAB distribué pour ces quatre processus. Les autres prompts conservent leur
protocole et leur finalité. La lecture d’un prompt direct comme contrat métier
de sa variante pilotée ne crée pas une deuxième session directe : le mode de
l’invocation active détermine l’unique rattachement.

Charger le skill CAB actif, son noyau et les seules références utiles, ou
l’interface documentée du même contrat pour un agent sans mécanisme de skill.
Vérifier la version du paquet et les capacités réellement actives. Les procédures,
commandes, transports et récupérations restent dans CAB, sans copie locale ici.
AGENTS.md conserve les règles du projet ; une indication de protocole alternatif
ne remplace pas CAB pour ces sept processus explicitement demandés. Signaler la
divergence sans modifier les fichiers du projet consommateur par déduction.

## Chargement du cadrage codeur

Résoudre `ACSP` dans le catalogue Actions de CAB pour le projet cible et
identifier son code, sa version, son SHA-256 et la longueur de sa source.
Transmettre la révision intégrale à la session codeur exacte avant le premier
mandat métier. Vérifier les traces natives de transmission et de chargement
corrélées au RUN et à la session. Un accusé textuel seul ne suffit pas.
Si la preuve manque, suspendre les mandats métier de cette session et
poursuivre les opérations indépendantes autorisées.

## Atelier de test et Nettoyage

Tous les prompts et mandats appliquent la même règle. Toute écriture de
test appartient à l’atelier privé du RUN sous /tmp/cab. Les sources et le
déploiement TED sont lus en lecture seule. La qualification s’arrête si
l’isolation requise est indisponible. Le Nettoyage vérifie les ressources
de tous les tests avant Publication et garde les reçus durables.

## Git et CI/CD de la session

CAB porte les opérations Git. Au démarrage, CAB enregistre l’état Git et
rattache le RUN. Réserver les chemins du mandat avec `session_git_reserve`
avant de les modifier. Après chaque étape vérifiée, transmettre seulement les
fichiers modifiés par cette session à `session_git_stage`, dans son index
isolé. Une réservation étrangère ou un fichier préexistant non autorisé
impose de conserver les travaux et de résoudre la protection signalée par CAB.

Le protocole CAB prend en charge le versionnage et la publication autorisée.
Appliquer le mandat de livraison et suivre le reçu de CAB.

Sans livraison autorisée, vérifier les modifications locales et rendre les
réservations via le parcours CAB sans livraison. Ne créer ni commit, ni tag,
ni push. Une demande de commit seul n’autorise pas une publication.
Conserver un reçu incertain et le consulter ; ne pas rejouer l’opération.

## Prévol, rattachement et indisponibilités

Avant toute opération de codage, identifier le projet canonique, le change
autorisé lorsqu’il est connu, la session native réelle, le RUN et le profil CAB.
Vérifier les capacités nécessaires, obtenir le rattachement effectif et conserver
son reçu, ses identités et ses références de reprise. Pour les sessions directes,
utiliser l’interface CAB prise en charge pour leur agent ; pour les sessions
pilotées, vérifier le mandat autonome, ses chemins, ressources et critères.
Aucun fournisseur, modèle, compte utilisateur, HOME ou nom de projet n’est imposé.
Le compte root et tout autre compte compatible utilisent leurs identités et
emplacements effectifs ; la présence d’un binaire ne prouve pas la qualification.

Si le contrat, l’identité native ou une capacité essentielle manque, signaler
l’exception d’outillage et ne pas commencer le codage hors CAB. Le diagnostic
autorisé et les récupérations déjà couvertes peuvent continuer ; toute installation
ou extension non autorisée attend la décision applicable. Aucun identifiant, reçu,
profil ou résultat n’est inventé. Une panne en cours de RUN conserve ses effets
et ressources protégés ; la reprise suit CAB, sans rejeu.

Un canal de notification push indisponible reste distinct d’une boîte durable
opérationnelle : conserver les avis et les consulter aux frontières actives
prévues par CAB, sans prétendre qu’un message a été reçu. L’échec du seul rapport
statistique global automatique ne bloque pas une session CAB rattachée ;
conserver les données et les mesures inconnues, sans reconstruction implicite.
Une télémétrie quantitative indisponible ne supprime pas, à elle seule, un
rattachement CAB déjà vérifié ; signaler sa couverture sans inventer de compteurs.

## Autonomie et priorité du profil courant

Avant codage piloté, développeur et orchestrateur tranchent les choix nécessaires
et cadrent change, critères, interfaces, ressources et décisions réservées.
L’autorisation initiale couvre les réalisations, essais, corrections, écritures
OpenSpec et rapports explicitement inclus. Le codeur gère ces opérations et la
coordination courante sans validation par commande, fichier, test ou sous-unité.
L’orchestrateur attend les exceptions ou le dossier final, avec les mécanismes
d’attente CAB ; aucune surveillance LLM périodique n’est ajoutée.

Les quatre motifs d’exception sont hors change, hors cadrage, outil nécessaire
absent et consultation web. L’accord d’exception est borné ; il ne crée aucune
permission ou ressource implicite. La revue finale examine code, critères, reçus,
révision et limites ; une demande de corrections rouvre le travail autonome.
En direct, l’agent reste codeur et valide ses travaux dans son mandat, sans
orchestrateur fictif ; les décisions réservées reviennent au développeur.

Cette branche prévaut pour les nouvelles sessions sur toute formulation
historique des sept prompts ou de leurs cadrages demandant une validation
intermédiaire, une permission par outil ou un mandat documentaire par fichier.
Ces procédures ne restent applicables qu’aux RUN historiques non migrés.
Une mise à jour du corpus ne migre aucun RUN actif : adoption explicite à
frontière sûre, identités et effets conservés, selon CAB.

Le rattachement obligatoire ne change pas les autorisations métier, les règles
Git, les critères d’archivage ou les conditions de terminaison propres au prompt.
La CI/CD de SCM/SCMP n’est pas importée dans les autres processus. La clôture
applique le profil CAB direct ou piloté au seul RUN éligible après les rapports
et contrôles requis, sans effacer les états des pairs.

## Responsabilités

| Mode | Propriétaire des déclarations et avis |
| --- | --- |
| SCM, CISM, ISM directs | L'agent qui réalise le mandat |
| SCMP, CISMP, ISMP sous mandat autonome qualifié | Le codeur, sous son identité native liée au RUN |
| Pilotage historique sans adoption autonome | L’orchestrateur, jusqu’au transfert explicite |
| ACSP autonome | Le codeur déclare, publie, reçoit et acquitte directement ; le parent arbitre les exceptions et réalise la revue finale |

Un résultat du codeur ne donne pas lieu à une publication concurrente par le
codeur et le parent. Une session autonome distincte conserve sa propre identité.
Le propriétaire ne s’attribue jamais l’identité d’un pair. Un transfert explicite
conserve les avis, acquittements et provenance historique, sans double propriétaire.
Avant codage, développeur et orchestrateur tranchent les choix nécessaires
d’interface, de priorité et de partage des ressources. Le protocole doit qualifier
la délégation et ses transports avant usage ; aucune capacité n’est supposée.

## Boucle commune

1. **Entrée et reprise** : identifier projet canonique, session native, RUN,
   mode et mandat ; charger le contrat CAB distribué applicable au mode invoqué et
   vérifier ses capacités. Réutiliser les identités et preuves de reprise.
   Rattacher la participation si le mécanisme est disponible et autorisé,
   puis consulter les avis conservés lorsque la session est active.
2. **Déclaration** : dès qu'un prérequis réel est identifié, déclarer son
   change, sa tâche ou sa capacité, le critère et la phase consommatrice.
   Les identifiants doivent rester stables ; un code de lot nécessite une
   attribution attestée. Une dépendance ne réserve pas le travail du fournisseur.
3. **Avant sélection et unité dépendante** : consulter les avis et vérifier
   dans les sources d'autorité les conditions réellement nécessaires à cette
   opération. Un change ouvert ou une ancienne alerte ne suffit pas à bloquer.
4. **Après validation utile** : publier un avis avec référence de preuve datée,
   portée exacte et, si disponible, empreinte. Distinguer contrat, réalisation,
   tests, livraison et activation. Sous mandat autonome, le codeur publie sans validation intermédiaire du parent.
   Les stades sont distincts : travail candidat, tests produits, acceptation finale,
   livraison et activation. Seuls leurs reçus d’autorité permettent de revendiquer
   les trois derniers. Un candidat peut servir aux essais autorisés sans valoir
   intégration acceptée. Utiliser le canal qualifié et les destinataires concernés.
5. **Traitement** : à réception, revalider ses propres critères. Consigner leur
   satisfaction, leur refus ou leur caractère non vérifiable. Acquitter un
   traitement achevé n'est pas valider la dépendance ; un contrôle empêché
   reste en attente et ne permet pas la poursuite dépendante.
6. **Avant pause ou clôture** : réconcilier les avis et effets incertains selon
   le protocole, conserver les preuves et appliquer les protections du mandat.
   Ne pas rejouer un envoi dont le résultat reste inconnu ni effacer les pairs.

Une consultation intervient aux frontières actives ci-dessus, sans sondage
périodique ni réveil d'une session en pause. Une reprise exige son autorisation
explicite et la revalidation des ressources. Réexaminer les dépendances lorsque
le périmètre, le contrat ou une preuve pertinente change.

## Politiques des mandats

- SCM et SCMP poursuivent les dépendances autorisées ; les extensions et
  spécifications hors périmètre sont préparées pour validation du développeur.
  Une dépendance seule ne déclenche pas un choix de pause ou arrêt.
- CISM/CISMP et ISM/ISMP poursuivent la recherche commune de candidats tant
  qu’aucune cible n’est adoptée et que le périmètre n’a pas été couvert. Ils
  conservent leur choix explicite de pause ou arrêt après épuisement des unités
  d’une cible imposée ou adoptée, ou absence de candidat démontrée. Les voies
  concrètes de déblocage sont présentées avant cette décision. La sélection
  progresse seulement jusqu’à une unité admissible ; après adoption, toutes
  les unités accessibles sont poursuivies. Toute demande d’interruption pour
  dépendance expose au développeur le bilan argumenté, les bancs autorisés et
  autres alternatives examinés, et la preuve d’impossibilité résiduelle selon
  l’obligation de réalisation de CISM. La décision reste explicite.
- ACSP autonome coordonne les unités dans son mandat ; seuls les dépassements
  de cadrage, d’interface, de priorité ou de ressources sont arbitrés par le parent.
  Un verrou temporaire ou une dépendance en réalisation ne déclenche pas une
  consultation systématique. Le codeur ne clôt pas seul la session et ne transforme
  pas un avis en approbation finale. Les profils historiques gardent leur relais.

Les mandats de lecture seule, permissions natives et réservations restent
applicables. Un avis n'accorde aucune permission, ne coche pas une tâche,
ne prouve pas la satisfaction d'un critère et ne lève aucune pause.

## Raccordement technique

CAB porte l'adaptateur `cab-session-coordination-1` : résolution et vérification
du contrat, commandes, états, stockage, transport, erreurs et réconciliation
restent définis dans ses références distribuées. Les prompts ne copient ni
ses scripts ni ses chemins d'installation. Aucun autre protocole ne remplace
CAB pour les sept processus de codage.

En direct, l'usage de la coordination ne crée pas d'orchestrateur et ne démarre
pas implicitement OpenCode ou les services de pilotage. Le suivi SGS du profil
direct CAB reste distinct de la télémétrie de pilotage.

Si une capacité accessoire manque alors que CAB reste rattaché, annoncer la
limite et poursuivre les unités indépendantes. Si l’adaptateur ou une capacité
essentielle manque, appliquer l’exception de prévol avant codage. Aucune
installation ou mise à jour non autorisée n’est implicite. Distinguer boîte persistante, notification native, traitement de l'avis
et satisfaction du critère. Une boîte disponible ne garantit pas un envoi natif.

## Preuves de raccordement

La qualification doit couvrir les échanges direct/direct, direct/piloté et
piloté/piloté, les exceptions et la revue finale ACSP au parent, les doublons,
l'indisponibilité, la
pause et la reprise explicites ainsi que le résultat natif incertain.
Les tests documentaires et les essais de transport isolés n'attestent pas à
eux seuls le comportement d'un agent consommateur en session réelle.


## Attentes et exceptions
Les codeurs échangent des avis ciblés sur les dépendances déclarées, sans conversation
permanente ni sondage LLM. Les attentes techniques sont mécaniques et ne conservent
pas de verrou partiel. Une preuve périmée reste non vérifiée. Un cycle est exposé ;
les travaux indépendants continuent. Un arbitrage insoluble dans les cadrages suit
l’exception hors cadrage ; toute extension de change reste explicitement autorisée.
Les consultations web et outils nécessaires absents conservent leurs exceptions.
Une pause explicite reste prioritaire ; un avis ne reprend jamais une session en pause.
