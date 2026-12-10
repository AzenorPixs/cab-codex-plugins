# global-project-statistics Specification

## Purpose
Produire, maintenir et interroger les statistiques de projet et de change avec
un moteur Python indépendant des agents, des orchestrateurs et du pilotage,
en conservant les preuves, les historiques et la cohérence du couple global.

## Requirements

### Requirement: Fichiers locaux statistiques maîtres
Les STATISTICS.md de chaque change MUST rester seuls maîtres, actifs, archivés
ou amendés. CAB MUST préserver texte, tableaux, agents, modèles, coûts, preuves
et révisions ; les mesures absentes ou contradictoires MUST rester explicites.
PG MUST être une projection locale vers base, sans écraser une modification
manuelle par une valeur stockée antérieurement en base.

#### Scenario: Amendement manuel
- **WHEN** un rapport local est amendé
- **THEN** la projection et son historique sont mis à jour depuis ses octets, les valeurs manuelles ne sont pas écrasées silencieusement

### Requirement: Catalogue et synchronisation automatiques
CAB MUST rattacher chaque change à un projet unique, même sans RUN, et conserver
les sources d’archives et amendements. Les éditions locales MUST déclencher une
projection rapide ; un rattrapage aléatoire de toutes les sources MUST survenir
au moins toutes les24heures. Un change ouvert sans codage MUST pouvoir ne pas
avoir de rapport sans être déclaré en erreur.

#### Scenario: Change non commencé
- **WHEN** un change ouvert n’a pas accueilli de session de codage
- **THEN** il est recensé, son rapport n’est pas créé et son absence est normale

### Requirement: Générations CAB et global dérivé
CAB MUST générer ou amender les statistiques après archivage et gérer leur mise
à jour pendant le codage, sans rédaction ni calcul LLM. Le global MUST concaténer
les sources locales disponibles de chaque change et signaler les manquants.
Après inventaire complet, un global absent MUST être généré automatiquement,
avec projection par projet en PG ; aucun registre JSON global n’est requis.

#### Scenario: Global absent
- **WHEN** CAB a inventorié complètement les sources d’un projet
- **THEN** il génère le global depuis les rapports locaux, sans chiffres inventés ni intervention LLM

### Requirement: Protections transactionnelles du service
Les écritures statistiques MUST passer par CAB et des réservations PG durables.
Aucun fichier .STATISTICS.lock MUST être créé. Un effet incertain MUST garder
sa protection jusqu’à vérification ; les publications MUST être atomiques,
vérifier la version locale attendue et respecter les comptes POSIX légitimes.

#### Scenario: Publication incertaine
- **WHEN** une écriture perd sa confirmation ou une source change concurremment
- **THEN** CAB conserve preuves et protection, sans réémettre aveuglément l’écriture ni remplacer une édition locale plus récente

### Requirement: Appelants sans prompt SGS autonome
Les prompts et skills MUST référencer le contrat CAB installé, sans résolution
d’un prompt SGS.md ni production de preuves statistiques par le LLM. Le codeur
MUST garder son autonomie ; seuls exceptions et revue finale sollicitent le parent.

#### Scenario: Session pilotée
- **WHEN** un codeur pilote ses périodes et termine son change
- **THEN** CAB gère rapports et synchronisation sans validation intermédiaire d’orchestrateur, avec reçus vérifiables

### Requirement: Veille ciblée des sources projet
CAB MUST regrouper les changements locaux par projet, détecter les mises à jour des tâches et des rapports, et rattraper les événements perdus. La projection DOIT conserver ses contrôles de sécurité et ses garanties de rattrapage.

#### Scenario: Modification de tâches ou de statistiques
- **WHEN** un fichier de tâches ou un rapport change dans une source surveillée
- **THEN** CAB programme la projection du projet concerné

#### Scenario: Débordement ou veille reconstruite
- **WHEN** la veille perd des événements ou qu'un chemin surveillé est remplacé
- **THEN** CAB rétablit la veille et rattrape les projections concernées

### Requirement: Retrait autorisé d’une archive OpenSpec

CAB MUST accepter le retrait d’une seule archive OpenSpec canonique et vérifier l’autorité, l’aperçu et les protections du dossier. Après le retrait, le chemin du rapport d’origine MUST sortir du registre SGS global. Lorsqu’une archive de remplacement déclare la conservation de ce rapport, sa contribution MUST rester dans le global avec sa provenance et son empreinte. CAB MUST recalculer le global et publier un reçu durable qui distingue retrait et recalcul.

#### Scenario: Demande portée par un RUN

- **WHEN** un prompt demande via MCP le retrait d’une archive qui figure exactement au mandat de son RUN
- **THEN** CAB MUST vérifier l’autorité du RUN et l’identité de l’archive. Si le mandat indique un remplacement, CAB MUST vérifier tous les remplacements approuvés et leurs preuves avant tout retrait.

#### Scenario: Demande manuelle

- **WHEN** un administrateur prévisualise puis confirme le retrait d’une archive via la commande SGS
- **THEN** CAB MUST vérifier la confirmation et appliquer les mêmes protections que pour un RUN.

#### Scenario: Demande interdite ou périmée

- **WHEN** l’autorité est absente, l’aperçu est périmé, l’archive est protégée par un RUN ou un bail, ou le dossier demandé est étranger
- **THEN** CAB MUST refuser l’effet.

#### Scenario: Recalcul après retrait

- **WHEN** CAB a vérifié le retrait de l’archive ciblée
- **THEN** CAB MUST retirer le chemin d’origine du manifeste global, recalculer le rapport depuis les sources restantes et vérifier l’identité du fichier publié. Sans déclaration de conservation, la contribution MUST sortir du global. Les contributions des autres archives et les reçus historiques MUST être conservés.

#### Scenario: Coexistence du rapport d’origine et de sa copie historique

- **WHEN** une archive de remplacement déclare le chemin canonique d’une archive d’origine et le SHA-256 de son rapport, et conserve une copie intègre du rapport
- **THEN** CAB MUST compter une seule contribution sous le chemin d’origine tant que l’archive d’origine existe. Une déclaration ambiguë ou un rapport manquant ou divergent MUST empêcher un retrait avec conservation.

#### Scenario: Retrait avec conservation statistique

- **WHEN** CAB vérifie une déclaration de conservation, l’égalité des rapports et la présence de la contribution d’origine dans le global courant, puis confirme le retrait
- **THEN** CAB MUST lire la copie locale sous l’archive de remplacement, identifier le chemin d’origine et le SHA-256, et vérifier que le global recalculé contient cette contribution une seule fois avant de sceller le reçu. Les autres contributions MUST rester présentes.

#### Scenario: Retrait d’une archive qui porte des contributions historiques

- **WHEN** l’archive à retirer porte encore des contributions historiques déclarées
- **THEN** CAB MUST refuser le retrait tant que ces contributions dépendent de ce dossier.

#### Scenario: Reprise sur reçu

- **WHEN** le retrait est confirmé et le recalcul doit reprendre
- **THEN** CAB MUST reprendre uniquement le recalcul sur le même reçu. Un effet de retrait incertain MUST rester protégé sans rejeu.

#### Scenario: Version distribuée

- **WHEN** CAB distribue la compétence SGS
- **THEN** elle MUST se référer à la version du paquet CAB sans numéro propre.

#### Scenario: Retrait au Nettoyage avec remplacement intégral

- **WHEN** un RUN à douze étapes porte un retrait approuvé avec au moins un remplacement archivé
- **THEN** CAB MUST exiger à l’étape 10 un reçu de retrait réussi et un recalcul SGS vérifié avant de permettre la Publication
- **AND** CAB MUST relire toutes les tâches légitimement validées de la source juste avant l’effet et vérifier que chaque tâche a un correspondant validé et une preuve attestée dans la couverture cumulée approuvée
- **AND** CAB MUST intégrer le retrait et la provenance dans le périmètre de publication du RUN

#### Scenario: Admission SGS et reprise du retrait

- **WHEN** un recalcul ou un retrait concurrent occupe le projet
- **THEN** CAB MUST différer le retrait avant tout effet
- **AND** une réconciliation sur preuve d’absence d’effet MUST conserver l’identité et le reçu initial avant toute continuation autorisée

#### Scenario: Rapport de clôture versionné avant une réconciliation

- **WHEN** la seule différence du remplacement par rapport au commit livré est son rapport de clôture `STATISTICS.md`
- **THEN** CAB MUST vérifier l’empreinte du rapport courant dans SGS, y compris si Git le suit déjà
- **AND** CAB MUST refuser toute autre différence et conserver les preuves du reçu d’origine

### Requirement: Présentation des contributions des archives retirées dans le global
Le rapport global MUST supprimer la rubrique autonome d’une ancienne archive après son retrait. Si une contribution est reprise, le rapport MUST la présenter sous le change d’accueil en identifiant le chemin d’origine et son empreinte.

#### Scenario: Une contribution reprise reste consultable après retrait
- **WHEN** une archive est retirée et sa contribution vérifiée est hébergée par un change de remplacement
- **THEN** le rapport global affiche une seule fois les mesures d’origine sous le change d’accueil
- **AND** l’ancien chemin est présenté comme provenance historique sans rubrique de change autonome

### Requirement: Statistiques de la reprise complète d’un change
Après une remise à zéro acceptée, SGS MUST retirer l’ancienne contribution active et recalculer le rapport global. À la clôture du RUN de reprise, le nouveau rapport MUST utiliser uniquement les mesures et preuves de ce RUN et conserver la traçabilité historique dans le service.

#### Scenario: Réouverture sous RCF ou RCFP
- **WHEN** CAB a supprimé le rapport de l’ancien cycle
- **THEN** SGS ne réintroduit pas ses données dans le global
- **AND** la clôture réintègre la nouvelle contribution sans doublon

### Requirement: Couverture intégrale avant retrait d’une archive reprise

Une archive partiellement reprise MUST rester en place. Le suivi des tâches
de cette archive MUST indiquer les reprises prouvées et les tâches restantes.

#### Scenario: Lot mixte

- **WHEN** une archive est entièrement reprise et qu’une autre contient une tâche sans reprise qualifiée
- **THEN** CAB MUST permettre le retrait de la première sur preuves et conserver la seconde et ses contributions SGS.

#### Scenario: Reprise d’une tâche d’origine ouverte

- **WHEN** une tâche d’origine ouverte est déclarée reprise
- **THEN** CAB MUST exiger une preuve de qualification de la tâche de destination.

### Requirement: Preuves des tâches historiques sans identifiant

CAB MUST accepter une référence non ambiguë pour une tâche historique
sans numéro et conserver les références numérotées existantes.

#### Scenario: Deux libellés historiques identiques

- **WHEN** le document contient deux tâches distinctes portant le même libellé
- **THEN** la ligne et l’empreinte du document distinguent leurs références et CAB contrôle chacune.

#### Scenario: Retrait Git préparé ou publié

- **WHEN** l’effet reste isolé dans le worktree
- **THEN** SGS MUST conserver l’origine dans la copie principale
- **AND** SGS MUST vérifier une seule contribution conservée après la publication.

### Requirement: SGS après projection vérifiée d’un retrait Git

CAB MUST réconcilier SGS sur le même reçu après avoir vérifié l’ensemble
du delta publié, y compris les amendements des archives partielles.

#### Scenario: Projection interrompue après disparition de l’origine

- **WHEN** l’archive retirée a déjà disparu mais que le report n’est pas encore vérifié
- **THEN** CAB MUST revérifier le delta avant de déclarer SGS réconcilié.
