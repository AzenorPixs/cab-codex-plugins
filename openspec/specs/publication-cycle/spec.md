# publication-cycle Specification

## Purpose

Séparer les statistiques du travail du journal opérationnel de publication et de clôture, avec chronologie PostgreSQL et vues Electric.

## Requirements

### Requirement: Cycle Publication versionné à12 étapes
CAB MUST créer les nouveaux cycles avec Initialisation/Prévol fusionnés, Analyse, Cadrage, Spécification, Versionning, Implémentation, Vérifications, Revue, Archivage, Nettoyage, Publication puis Clôture. CAB MUST conserver le profil et les numéros des anciens RUN.

#### Scenario: Nouvelle session et session historique
- **WHEN** un nouveau RUN est créé après activation
- **THEN** son étape 10 est Nettoyage, sa Publication est à l’étape 11 et sa Clôture à l’étape 12. Les passages historiques gardent leurs numéros et libellés du profil enregistré.

### Requirement: Statistiques gelées avant publication
Pour les RUN du profil précédent, CAB MUST inclure l’archivage dans les mesures puis figer les statistiques avant les commits, envois, générations et publications d’artefacts. CAB MUST conserver les reçus et durées opérationnels hors des statistiques gelées du profil précédent. Pour les nouveaux RUN, la Publication fige les sources et la collecte native continue jusqu’à la fin attestée du travail.

#### Scenario: Build et publication après archivage
- **WHEN** les mesures d’un RUN du profil précédent sont figées à l’étape 10
- **THEN** les opérations des étapes 11 et 12 ne modifient pas leurs valeurs, même pendant leur suivi ou une reprise.

### Requirement: Projet immuable pendant Publication et Clôture
CAB MUST figer les sources avant publication. Les constructions MUST utiliser un espace isolé et conserver les artefacts hors des sources. Publication et Clôture MUST préserver le code et les spécifications. La première Action de Publication peut modifier le seul `CHANGELOG.md` racine, avant le gel. Pour le nouveau profil, la Clôture peut écrire localement les rapports statistiques.

#### Scenario: Remédiation nécessitant une correction
- **WHEN** un build échoue et une modification de source est nécessaire
- **THEN** une nouvelle itération de travail est ouverte avant écriture et les reçus et durées précédents sont conservés.

### Requirement: Chronologie persistante avec sous-étapes et itérations
PG MUST conserver chaque passage d'étape ou sous-étape avec son début, sa fin et sa durée observés. Une réitération MUST créer un nouveau passage ; la durée cumulée et le nombre d'itérations MUST être calculés sur ces passages. Chaque cycle complet1→12 MUST posséder sa propre durée.

#### Scenario: Deux tentatives de construction
- **WHEN** une construction échoue puis réussit après reprise
- **THEN** les deux passages sont conservés, avec leurs états, horodatages et durées, et leur cumul est actualisé.

### Requirement: Vues temps réel sans données inventées
La vue session et son Overview MUST utiliser les données PG diffusées par Electric. Une étape cliquable MUST afficher ses détails, sous-étapes et itérations. Sans donnée mémorisée, la vue MUST rester vide et ne MUST pas produire de date, durée ou statut fictif.

#### Scenario: Consultation d'une étape historique sans données
- **WHEN** aucune donnée temporelle n'a été enregistrée
- **THEN** aucun détail temporel fictif n'est affiché.

### Requirement: Identité de l'artefact publié et installé
Une livraison Debian demandant une preuve de paquet MUST porter l’empreinte du paquet effectivement publié. CAB MUST conserver séparément les preuves Git. Une correction de preuve MUST vérifier les assets distants et préserver les anciennes preuves.

#### Scenario: Tag Git et paquet Debian
- **WHEN** leurs empreintes diffèrent
- **THEN** CAB ne les assimile pas ; la preuve du paquet est établie sur les octets vérifiés de l’asset.

### Requirement: Commit local propre à la phase Statistiques
Pour les RUN du profil précédent dont le parcours prévoit un commit, la phase Statistiques MUST committer localement les seuls rapports qu’elle modifie. CAB MUST vérifier leurs empreintes et conserver les autres modifications et indexations. Ce commit reste distinct du commit de publication et ne déclenche ni tag ni envoi distant. Le nouveau profil fait l’objet de la règle de statistiques en Clôture.

#### Scenario: Rapport réécrit et BLOCKERS.md préexistant modifié
- **WHEN** la phase du profil précédent réécrit les deux rapports statistiques alors qu’un `BLOCKERS.md` préexistant a été modifié par ailleurs
- **THEN** son commit contient seulement les deux rapports et conserve les autres modifications et indexations.

#### Scenario: Change sans commit demandé
- **WHEN** la phase du profil précédent produit ses rapports pour un parcours sans commit
- **THEN** les rapports sont conservés localement et la phase préserve les références Git.

#### Scenario: Rapports déjà à jour
- **WHEN** la phase du profil précédent ne modifie aucun rapport
- **THEN** CAB ne crée aucun commit.

### Requirement: Travail observé et attente par étape
L’Overview MUST séparer le travail attesté du temps d’attente. CAB MUST borner les intervalles au passage d’étape et éviter de compter deux fois les chevauchements. La durée totale du cycle reste une durée écoulée. CAB MUST laisser vide toute durée dont les preuves manquent.

#### Scenario: Initialisation restée ouverte pendant la nuit
- **WHEN** aucun tour ni effet CAB observé ne couvre une partie d’un passage et que la télémétrie couvre cette période
- **THEN** CAB affecte cette partie à l’attente et la distingue du travail.

### Requirement: Horodatages de Revue et Clôture
CAB MUST utiliser les événements observés de demande et décision pour la Revue, et de début et fin pour la Clôture. CAB MUST préserver les traces historiques. Une revue non exigée MUST apparaître comme non requise si CAB ne dispose d’aucun passage.

#### Scenario: Clôture historique avec deux événements
- **WHEN** un RUN clôturé dispose d’un événement de début de finalisation et d’un reçu de clôture
- **THEN** l’Overview présente les dates observées même si aucun passage de Clôture n’a été conservé.

### Requirement: Cycle complet horodaté et suivi par Electric
CAB MUST vérifier les deux bornes de chacune des douze étapes avant de compter un cycle complet. Une étape non requise MUST être enregistrée à l’heure de la décision. Les listes de sessions, les archives et le détail du RUN MUST afficher les étapes du profil réel et se rafraîchir via Electric.

#### Scenario: Revue facultative lors d’un cycle complet
- **WHEN** CAB franchit la Revue car la politique du RUN ne l’exige pas
- **THEN** CAB enregistre la décision à cet instant et compte le passage sans temps de travail.

### Requirement: Relances d’inactivité par rôle
CAB MUST adresser un texte lisible à la session authentifiée du codeur ou de l’orchestrateur qui doit agir. Il MUST conserver le texte et la preuve de remise dans la vue du RUN. En l’absence de transport vérifiable, CAB MUST afficher le rappel dans le RUN et identifier sa remise comme non confirmée.

#### Scenario: Aucune nouvelle après trois rappels
- **WHEN** l’agent reste inactif après trois relances au premier délai
- **THEN** CAB relance une fois au deuxième délai, puis une dernière fois au troisième délai.

#### Scenario: Configuration et reprise d’activité
- **WHEN** l’administrateur ouvre Administration → Agents
- **THEN** il peut modifier chacun des trois délais, initialisés à 5 minutes, 30 minutes et 4 heures.
- **AND** une nouvelle activité réelle remet la cadence au premier délai.

### Requirement: Entrée et validation d’étape par l’agent responsable
Pour les nouveaux RUN, le codeur direct ou l’orchestrateur piloté MUST annoncer en texte chaque début et chaque retour puis enregistrer l’entrée dans CAB. CAB MUST démarrer les tâches prévues à l’entrée. Il MUST accepter la validation de l’agent et l’avancement seulement après la réussite des tâches CAB du passage.

#### Scenario: Tâche de vérification en cours
- **WHEN** l’agent demande à valider l’étape pendant qu’un contrôle attendu est en cours
- **THEN** CAB conserve l’étape ouverte et affiche le retour attendu. Après réussite, l’agent valide sa part et peut avancer.

### Requirement: Réitérations et clôture contrôlées
L’agent responsable MUST pouvoir revenir à une étape antérieure en préservant les effets dont le résultat reste indéterminé. CAB MUST ouvrir une nouvelle tentative et conserver les reçus historiques. La clôture réussie MUST exiger les validations applicables, les résultats CAB réussis et la validation finale de l’agent.

#### Scenario: Retour après un échec connu
- **WHEN** un résultat échoue et l’agent revient à une étape de son choix
- **THEN** CAB distingue les tentatives et exige de nouvelles validations à partir de l’étape choisie.

#### Scenario: Rapport CAB encore attendu à la clôture
- **WHEN** un retour CAB attendu ou une preuve de clôture manque
- **THEN** CAB présente la preuve manquante et conserve le RUN ouvert.

### Requirement: Actions d’étape attestées et horodatées
CAB MUST réutiliser les passages enfants PostgreSQL pour tracer les actions réellement effectuées. Chaque action MUST identifier sa tentative parente, son origine, son état et ses dates observées. L’Overview MUST recevoir les changements via Electric et afficher seulement les actions attestées.

#### Scenario: Contrôle terminé après un retour en arrière
- **WHEN** le résultat d’un contrôle arrive après l’ouverture d’un autre passage
- **THEN** CAB met à jour l’action du passage où ce contrôle a démarré. Un reçu répété ne crée aucun doublon.

#### Scenario: Action facultative absente
- **WHEN** une action du catalogue n’a pas eu lieu sur ce RUN
- **THEN** aucun passage d’action n’est créé et l’Overview ne l’affiche pas.

### Requirement: Validation de la liste des mandats à l’Initialisation
Pour un nouveau RUN, l’agent responsable MUST enregistrer sa validation de la liste exacte des mandats déclarés avant de terminer l’Initialisation. CAB MUST conserver la liste horodatée avec le passage. Cette validation ne MUST modifier aucune autorité ni permission. La mise à jour système de l’hôte MUST rester extérieure à cette liste.

#### Scenario: Confirmation du périmètre de session
- **WHEN** les mandats déclarés pour le change sont SCM et CICDF
- **THEN** CAB attend leur confirmation exacte. L’Overview montre la liste quand l’agent l’a validée.

### Requirement: Deux actions observées pour les rapports statistiques
CAB MUST tracer séparément le calcul et la validation des statistiques du change et des statistiques globales. Chaque action MUST porter ses propres horodatages et son résultat, dans la tentative qui l’a effectuée.

#### Scenario: Échec avant le calcul global
- **WHEN** le traitement du change échoue avant le lancement du global
- **THEN** seul le passage du traitement réalisé apparaît.

### Requirement: Ventilation des durées sans double comptage
L’Overview MUST répartir le temps borné entre CAB, Agent(s) et Attente. CAB MUST recevoir les chevauchements. Le reste sans preuve suffisante de travail MUST être attribué à l’Agent. Les trois colonnes MUST totaliser la durée affichée, après arrondi. L’Overview MUST afficher les valeurs de durée seules.

#### Scenario: Travail simultané
- **WHEN** CAB et un ou plusieurs agents travaillent au même instant
- **THEN** cet instant est attribué à CAB une seule fois.

#### Scenario: Preuve de travail indisponible
- **WHEN** un intervalle borné ne peut pas être attribué d’après les preuves réelles
- **THEN** il est classé dans Agent(s). La provenance reste enregistrée en base et aucun libellé supplémentaire n’est affiché.

#### Scenario: Arrondi des colonnes
- **WHEN** une ventilation est affichée au dixième de seconde
- **THEN** CAB, Agent(s) et Attente totalisent exactement la durée totale affichée.

### Requirement: Action conditionnelle du bilan de blocage
CAB MUST enregistrer une action pour l’écriture constatée de BLOCKERS.md ou la rédaction attestée par l’agent dans le passage courant. Il MAY accepter le nom historique BLOCKER.md. Le chemin et une empreinte MUST être contrôlés dans le change courant. En l’absence de bilan produit, aucune action correspondante MUST être affichée.

#### Scenario: CISM ou CISMP sans bilan de blocage
- **WHEN** le parcours ne produit aucun fichier de bilan
- **THEN** aucune action de bilan n’apparaît dans l’Overview.

### Requirement: Projection PostgreSQL des durées de passage et de cycle
CAB MUST conserver les totaux répartis, la part du temps attribuée à l’Agent faute de trace et la référence du calcul par passage et par cycle. Une nouvelle preuve MUST permettre de réviser ces totaux, même pour un RUN archivé. Electric MUST actualiser les vues suite aux mises à jour.

#### Scenario: Ventilation partielle du RUN 218
- **WHEN** une tentative Statistiques bornée reste sans preuve précise de travail
- **THEN** CAB conserve l’attente observée et attribue le reste à l’Agent.

#### Scenario: Travail observé pendant un passage en cours
- **WHEN** un retour mesuré est disponible avant la fin du passage
- **THEN** CAB enregistre et affiche les totaux jusqu’aux dernières bornes observées via Electric. La date de fin reste vide jusqu’à la terminaison du passage.

#### Scenario: Terminaison affichée en direct
- **WHEN** une étape se termine
- **THEN** CAB persiste ses trois durées et sa date de fin ensemble. L’événement Electric n’affiche aucun passage terminé avec des totaux en attente du recalcul périodique.

#### Scenario: Preuve tardive
- **WHEN** une preuve fournit les bornes d’un travail précédemment attribué à l’Agent faute de trace
- **THEN** CAB réattribue sa durée au responsable et actualise la projection sans modifier le reçu initial.

### Requirement: Horodatages des actions et passages terminés
Un nouveau passage ou une nouvelle action MUST recevoir sa date de début à son ouverture et sa date de fin à sa terminaison connue. Une validation ponctuelle MUST porter l’instant observé aux deux bornes. Les dates historiques manquantes MUST rester non attestées.

#### Scenario: Verrou refusé avant rendu Statistiques
- **WHEN** l’admission au rendu échoue avant tout calcul
- **THEN** CAB termine les actions de préparation et d’admission effectivement réalisées avec leurs dates. Aucun calcul du change ou global n’est créé pour cette tentative.

### Requirement: Mise à jour de l’hôte indépendante du change
La clôture du RUN MUST dépendre des preuves du change et de la publication. CABU MUST rester indépendant du cycle. Le système MUST conserver la version et l’autorité du mandat explicite de mise à jour. Après la clôture et l’archivage, il MUST transmettre une demande idempotente à cab-update.service pour le paquet attesté. L’appel explicite cab update reste disponible.

#### Scenario: Livraison CAB avant mise à jour locale
- **WHEN** toutes les validations et preuves de publication sont présentes mais CABU n’a pas démarré
- **THEN** le RUN peut clôturer et être archivé. La mise à jour ne modifie pas son reçu.

#### Scenario: Historique d’activation
- **WHEN** une ancienne étape contient une action émise par la mise à jour de l’hôte
- **THEN** l’Overview des étapes masque l’action CABU et conserve les preuves historiques.

#### Scenario: Mise à jour automatique explicitement autorisée

- **WHEN** une livraison directe de CAB porte `post_close_cabu=true` et une preuve de publication du paquet, et que le RUN est clôturé
- **THEN** CAB archive la session si nécessaire puis crée une seule demande système, attachée au SHA-256 du paquet attesté
- **AND** un reçu déjà présent est conservé après redémarrage
- **AND** une divergence du paquet interdit son installation
- **AND** en l’absence du mandat ou des preuves le service ne demande aucune installation

#### Scenario: Livraison sélectionnée par le sceau avec une autre révision

- **WHEN** la clôture sélectionne la preuve authentifiée d’une livraison alors que les révisions de clôture et de publication diffèrent
- **THEN** CAB MUST réutiliser cette preuve pour admettre le reçu CABU du RUN avec l’empreinte du paquet attesté
- **AND** un ancien refus de vérification doit pouvoir être réévalué avant la première admission du même reçu, sans rejouer la livraison
- **AND** un reçu déjà admis, un paquet divergent ou une preuve insuffisante garde ses protections.

### Requirement: Bloc Session multionglet
Le bloc MUST garder le titre « Session | Change » de style forge, avec icône, barre verticale et trait horizontal, sous les onglets.

#### Scenario: Consulter les tâches du change
- **WHEN** Change est ouvert
- **THEN** toutes les tâches et leurs états sont visibles.

#### Scenario: Consulter un autre onglet pendant une mise à jour PostgreSQL
- **WHEN** Electric signale une évolution
- **THEN** les onglets restent à jour et les étapes restent cliquables.

### Requirement: Unités des durées affichées
Une durée supérieure à 60 secondes MUST s’afficher en minutes et secondes. Une durée supérieure à 60 minutes MUST s’afficher en heures, minutes et secondes. Le formatage MUST préserver la décimale utile et ne MUST pas modifier la valeur enregistrée.

#### Scenario: Durée d’itération longue
- **WHEN** une itération dure 641,2 secondes
- **THEN** elle s’affiche comme 10 min 41,2 s.

### Requirement: Informations et finalisation visibles
Les onglets MUST présenter les données utiles directement.

#### Scenario: Ouvrir Informations
- **WHEN** Informations est ouvert
- **THEN** aucune ligne Phase, aucun doublon du titre ni badge d’état introductif ne s’affiche.

#### Scenario: Afficher les preuves
- **WHEN** Finalisation est ouverte
- **THEN** les preuves affichables sont toutes visibles sans accordéon.

### Requirement: Sous-onglets du cycle
Le bloc MUST séparer le résumé des détails du cycle réel.

#### Scenario: Parcourir les étapes du cycle
- **WHEN** Étapes du cycle est sélectionné
- **THEN** Résumé conserve la liste et les durées et précède les onglets 1 à 12 du cycle de publication.

#### Scenario: Ouvrir le détail
- **WHEN** un numéro est activé dans le résumé
- **THEN** son onglet affiche directement les détails, itérations et actions.

### Requirement: Synthèse persistée des itérations du RUN
CAB MUST persister dans PostgreSQL le nombre d’itérations, les bornes et la durée du dernier cycle, le cumul de tous les cycles mesurés et leurs ventilations CAB, Agent(s), Attente, sans double comptage. Electric MUST diffuser cette synthèse au RUN autorisé. Les données absentes ou partielles MUST être signalées. Informations MUST reprendre l’ordre défini par le scénario suivant.

#### Scenario: Consulter Informations
- **WHEN** Informations est ouvert
- **THEN** mandat, étape, nombre d’itérations, début et fin du dernier cycle, total des cycles, CAB, Agent(s), Attente, demandes indécises, cause/attente et RUN bloquants apparaissent dans cet ordre.

#### Scenario: Deux itérations terminées et une ouverte
- **WHEN** deux cycles mesurés et un cycle ouvert existent pour le RUN
- **THEN** le compteur vaut trois, le cumul contient les deux durées connues, sa couverture est partielle et la fin et durée du dernier cycle restent non observées.

#### Scenario: Actualisation des preuves
- **WHEN** une projection temporelle évolue
- **THEN** CAB persiste la nouvelle synthèse et Electric actualise Informations et Résumé sans changement d’onglet.

### Requirement: Durées explicites du résumé et des actions
Résumé MUST afficher « Durée totale de tous les cycles » sous les étapes, et « Durée totale du dernier cycle » après une barre verticale à droite du titre des étapes. Chaque tableau Actions · Itération MUST ajouter Durée après Retour ou validation. Le format commun MUST afficher des secondes jusqu’à 60 secondes incluses, minutes et secondes au-delà, heures, minutes et secondes au-delà de 60 minutes. Une durée absente MUST rester non observée.

#### Scenario: Action longue et deux cycles
- **WHEN** une action dure 3661,2 secondes et les deux cycles durent 100 et 200 secondes
- **THEN** la colonne affiche 1 h 1 m 1,2 s dans un onglet d’étape, le cumul affiche 5 min 0 s et le dernier cycle 3 min 20 s.

#### Scenario: Unités des douze onglets d’étape

- **WHEN** une durée est affichée dans un sous-onglet d’étape
- **THEN** ses unités sont `h`, `m` et `s` selon les seuils communs
- **AND** Résumé et les autres vues conservent le format commun

### Requirement: Informations de session en lignes de bloc forge
Le corps de l’onglet Informations MUST utiliser une ligne par information avec un libellé à gauche et sa valeur à droite. Le détail du RUN MUST fournir la synthèse persistée. L’indisponibilité du détail des étapes MUST laisser visibles les compteurs enregistrés.

#### Scenario: Détail des étapes indisponible
- **WHEN** le détail des étapes échoue et que le RUN contient une synthèse persistée
- **THEN** les lignes du bloc Informations affichent les données persistées et demeurent actualisées par Electric.

### Requirement: Tokens observés du cycle de session

CAB MUST conserver dans une table PostgreSQL les comptes entiers de tokens entrants, sortants, lus dans le cache et écrits dans le cache, associés au projet, au change, à la session et au RUN. Il MUST distinguer le codeur et l’orchestrateur et conserver une mesure native une seule fois.

#### Scenario: Cumul par rôle

- **WHEN** une mesure native est attribuable à une action d’une étape du cycle
- **THEN** elle contribue au cumul de cette action, de son étape, de l’itération, de la session et du change, sous le même rôle
- **AND** la répétition de la collecte ne modifie pas les cumuls

#### Scenario: Mesure absente ou attribution partielle

- **WHEN** le compteur natif manque ou son attribution à une action est ambiguë
- **THEN** CAB laisse le compteur indisponible à la granularité non mesurée et conserve la contribution aux niveaux attestés

#### Scenario: Relecture d’une mesure historique

- **WHEN** CAB relit une source native déjà persistée
- **THEN** la mesure conserve son identité et ses cumuls ne sont comptés qu’une fois
- **AND** Tw reste indisponible lorsque la valeur native est absente

#### Scenario: Actualisation des compteurs

- **WHEN** une mesure observée est persistée
- **THEN** les tableaux concernés et Résumé se mettent à jour via Electric
- **AND** Résumé expose la durée et les quatre compteurs du dernier cycle et le cumul de tous les cycles
- **AND** les tableaux utilisent Te, Ts, Tr et Tw et ajoutent les quatre compteurs de l’orchestrateur en mode piloté
- **AND** la présentation emploie K, M ou B selon le seuil et au plus deux décimales

### Requirement: Ajout tracé de mandats à un RUN actif

L’autorité du RUN MUST pouvoir ajouter des mandats explicitement autorisés par le développeur pendant une session active et avant le gel. CAB MUST conserver le cadrage et les validations antérieures, puis journaliser l’ajout, l’autorité et la référence de l’autorisation sur l’étape courante. Les opérations autorisées restent soumises à leurs contrôles propres.

#### Scenario: Ajout après l’initialisation

- **WHEN** le propriétaire direct ou l’orchestrateur désigné ajoute un mandat autorisé à un RUN éligible
- **THEN** le catalogue expose la liste effective et l’étape courante affiche les ajouts
- **AND** une répétition de la même demande restitue le même reçu

#### Scenario: Autorité insuffisante ou CABU

- **WHEN** un autre acteur demande un ajout ou tente d’intégrer CABU au cycle
- **THEN** CAB refuse la demande sans modifier la liste

### Requirement: Disposition des cumuls du cycle de session

CAB MUST afficher le cumul des tokens entrants, sortants, lus dans le cache et écrits dans le cache dans le même encadré que les durées de chaque étape. Résumé MUST afficher le libellé « Totale de tous les cycles » en gras, la durée et les quatre cumuls sur une même ligne logique. Résumé MUST omettre la ligne « Total de la session ».

#### Scenario: Encadré d’étape sur ordinateur et mobile

- **WHEN** le détail d’une étape observée est affiché
- **THEN** les tokens cumulés de l’étape s’affichent à droite des durées si la largeur disponible le permet
- **AND** sur écran étroit ils s’affichent sous les durées dans le même encadré

#### Scenario: Informations et détail des étapes indisponible

- **WHEN** une session est ouverte dans Informations
- **THEN** les lignes « Tokens Entrant total des cycles », « Tokens Sortant total des cycles », « Tokens lus dans le cache total des cycles » et « Tokens écrits dans le cache total des cycles » suivent la durée totale d’attente
- **AND** elles exploitent la synthèse du RUN actualisée par Electric même si le détail des étapes est indisponible
- **AND** les contributions des deux rôles sont identifiables en session pilotée

### Requirement: Statistiques en dernières actions de Clôture
CAB MUST conserver la Publication à l’étape 11 et la Clôture à l’étape 12, ainsi que le profil des RUN existants.

#### Scenario: Passage vacant
- **WHEN** un RUN historique ouvre et valide le passage Vacante de son profil enregistré
- **THEN** CAB conserve ses deux bornes sans exécuter de tâche à ce passage.

#### Scenario: Dernier tour de codage
- **WHEN** les preuves de publication et la validation finale applicable sont acquises
- **THEN** CAB attend la fin native attestée du travail de chaque rôle applicable, collecte les durées et les tokens disponibles à cette borne, puis écrit le rapport du change et le rapport global, dans cet ordre.
- **AND** le reçu de fermeture du RUN intervient après ces dernières actions, sans commit, tag ni envoi distant de clôture.

#### Scenario: Télémétrie tardive
- **WHEN** le dernier tour est encore actif ou sa borne manque
- **THEN** CAB attend la preuve de fin et conserve le RUN ouvert.

#### Scenario: Tour de clôture suivi d’un nouveau tour
- **WHEN** le journal natif vérifié atteste la fin du tour portant la validation finale d’un RUN direct
- **THEN** CAB collecte la télémétrie jusqu’à cette fin, même si un tour ultérieur est ouvert
- **AND** les entrées de compaction sans télémétrie ne bloquent pas la lecture des bornes et des compteurs.

### Requirement: Rapports admissibles inclus dans la Publication
Pour un RUN du nouveau profil, CAB MUST intégrer dans le snapshot Git de toute publication autorisée les fichiers `STATISTICS.md` et `BLOCKERS.md` admissibles du projet, quelle que soit leur provenance, leur date, leur quantité ou le mandat de publication. CAB MUST vérifier la cohérence des contenus et des index entre admission et commit. Le commit de publication les propage aux forges configurées.

#### Scenario: Rapports différés sur plusieurs RUN
- **WHEN** une publication est autorisée avec des rapports du projet en attente issus de plusieurs sessions et archives
- **THEN** les rapports admissibles entrent dans le commit et ses envois aux forges pour les périmètres change et projet.

#### Scenario: Modification concurrente
- **WHEN** un rapport sélectionné change après le snapshot de publication
- **THEN** CAB refuse le commit de ce snapshot divergent avant de modifier les références.

### Requirement: Tableau compact des passages par étape

Dans les douze onglets, CAB MUST garder une ligne par passage. Cycle, Début, Fin, CAB, Agents et Attentes MUST utiliser des gabarits fixes. Les colonnes de tokens MUST partager une largeur suffisante pour `999 999,9999`. État MUST recevoir la largeur restante. Le défilement horizontal MUST rester limité au tableau.

#### Scenario: Colonnes dans les douze onglets

- **WHEN** un onglet d’étape affiche ses passages
- **THEN** le tableau affiche Cycle, Début, Fin, CAB, Agents et Attentes, puis Te, Ts, Tr, Tw, puis CTe, CTs, CTr et CTw pour chaque rôle applicable, puis État
- **AND** les colonnes CTe, CTs, CTr et CTw affichent les coûts fournis pour le passage et restent vides quand ces coûts sont indisponibles
- **AND** le texte complet d’une valeur dépassant sa colonne reste consultable dans son infobulle

#### Scenario: Largeurs fixes des colonnes de passage

- **WHEN** un onglet affiche le tableau Cycle
- **THEN** Cycle est dimensionné sur son titre suivi de deux espaces
- **AND** Début et Fin sont dimensionnés sur une date complète avec heures, minutes et secondes suivie de trois espaces
- **AND** CAB, Agents et Attentes sont dimensionnés sur le même gabarit `9999,9 s` suivi de quatre espaces

#### Scenario: Compteurs de tailles différentes

- **WHEN** les compteurs ont des contenus de tailles différentes
- **THEN** les huit colonnes de chaque rôle partagent la largeur de `999 999,9999` suivi de trois espaces ordinaires
- **AND** toute valeur dont le format dépassera cette largeur reste consultable en entier dans son infobulle

#### Scenario: Espace disponible pour une ligne complète

- **WHEN** la largeur disponible suffit à afficher toutes les colonnes
- **THEN** État reçoit la largeur restante et le tableau n’a pas de défilement horizontal
- **AND** lorsque la largeur devient insuffisante, le tableau défile horizontalement sans faire déborder la page

#### Scenario: Passage en cours

- **WHEN** un passage est en cours
- **THEN** une icône rotative accompagne le libellé « En cours » dans la colonne État
- **AND** l’icône reste fixe si la préférence de réduction des animations est activée

#### Scenario: Passage annulé

- **WHEN** un passage est annulé
- **THEN** un triangle jaune avec un point d’exclamation accompagne le libellé « Annulé » dans la colonne État

#### Scenario: Passage terminé

- **WHEN** un passage est terminé
- **THEN** une coche verte accompagne le libellé « Terminé » dans la colonne État

#### Scenario: Passage non exécuté

- **WHEN** un passage porte l’état « Non exécuté »
- **THEN** un cercle gris avec un tiret accompagne son libellé dans la colonne État

#### Scenario: Aligner Cycle et Actions

- **WHEN** un sous-onglet d’étape affiche Cycle et un tableau Actions
- **THEN** les zones de ces tableaux partagent les mêmes bords gauche et droit
- **AND** les en-têtes et cellules d’Actions adoptent la typographie de Cycle

### Requirement: Réconciliation autonome d’une admission de publication incertaine

CAB MUST conserver le prévol et le reçu original d’une admission incertaine. Il MUST vérifier l’identité du RUN, la version, la portée et la révision. Toute reprise conserve ces paramètres et reçoit sa propre référence. La reprise est unique sauf pour un interblocage PostgreSQL identifié, qui autorise jusqu’à trois reprises avec délais croissants.

#### Scenario: Livraison déjà créée

- **WHEN** le résultat de l’admission est incertain et qu’un reçu durable correspond au même RUN, à la version, à la portée et à la révision
- **THEN** CAB rattache ce reçu et suit son état sans créer de deuxième livraison

#### Scenario: Admission interrompue sans effet

- **WHEN** l’exécution de l’admission est terminée ou son worker est prouvé arrêté, aucun effet Git ou de construction et publication n’est détecté, et le prévol avant et après l’incident concorde pour les sources, les index, les références locales et distantes et la configuration de livraison
- **THEN** CAB conserve le reçu `UNKNOWN`, enregistre la preuve `FAILED_NO_EFFECTS` et admet une nouvelle tentative pour la même version et la même portée dans la limite applicable

#### Scenario: Preuve incomplète ou effet possible

- **WHEN** le prévol est absent ou divergent, un effet concurrent est possible ou le nombre maximal de reprises a été atteint et aucun reçu compatible n’est disponible
- **THEN** CAB conserve l’incertitude et sa protection

#### Scenario: Interblocage de l’admission

- **WHEN** PostgreSQL signale un interblocage `40P01` et que le contrôle d’absence d’effet est complet
- **THEN** CAB conserve la preuve et met la reprise suivante en attente d’un délai croissant
- **AND** après trois reprises, une admission encore incertaine reste protégée
- **AND** les mises à jour d’état du connecteur gardent un verrou d’écriture compatible avec les contrôles de clés étrangères

#### Scenario: Inventaire avec changelog attesté

- **WHEN** la réconciliation avant effet observe que le seul écart d’inventaire est le changelog attesté de la tentative
- **THEN** CAB MUST pouvoir reprendre la publication sur le même reçu après vérification de ses octets et de son index
- **AND** CAB MUST conserver la qualification applicable et la preuve originale

#### Scenario: Changelog expiré et retour nécessaire

- **WHEN** la réconciliation prouvée avant effet exige un retour à Nettoyage ou Vérifications et que le seul bail d’écriture expiré concerne ce changelog
- **THEN** CAB MUST autoriser le passage prescrit après relecture de la preuve, de la révision, du HEAD et de l’index sous verrou
- **AND** CAB MUST refuser l’écart d’empreinte, la réservation concurrente ou un effet non réconcilié

#### Scenario: Interblocage avant la première étape du worker

- **WHEN** PostgreSQL annule la transaction de prise en charge ou de projection initiale avec le code 40P01
- **THEN** CAB MAY retenter uniquement ce travail de base de données, jusqu’à trois fois avec attente croissante
- **AND** l’échec après la frontière de cette transaction MUST conserver le parcours de réconciliation du reçu

### Requirement: Pictogramme de passage indéterminé

Dans les tableaux des douze onglets d’étape, CAB MUST accompagner le libellé « Indéterminé » d’un point d’interrogation dans un rond bleu.

#### Scenario: Passage indéterminé

- **WHEN** un passage est indéterminé
- **THEN** le pictogramme et le libellé restent visibles dans la cellule État sur une ligne

### Requirement: Agents observés des passages d’étape

CAB MUST conserver dans PostgreSQL, dans `sessions_agents`, les modèles et niveaux de raisonnement observés pour les passages et rôles applicables. CAB MUST résoudre le fournisseur depuis le catalogue des modèles et fournisseurs lorsque le rapprochement est univoque. Le détail du RUN MUST afficher « LLM par itérations de l’étape » directement sous « Itérations de l’étape » dans le même espace de défilement.

#### Scenario: Observer le rôle et les réglages

- **WHEN** un modèle est observé pendant un tour qui recoupe un passage
- **THEN** CAB conserve le modèle, le raisonnement disponible et le type « Codage » ou « Orchestrateur » établi dans le RUN
- **AND** une nouvelle collecte des mêmes réglages ne duplique pas la ligne
- **AND** un fournisseur ambigu ou un raisonnement absent demeure indisponible

#### Scenario: Aligner Agents sous Cycle

- **WHEN** le tableau « Itérations de l’étape » est affiché
- **THEN** « LLM par itérations de l’étape » suit immédiatement « Itérations de l’étape », avec les mêmes trois premières colonnes et les mêmes largeurs
- **AND** Type est dimensionné pour « Orchestrateur » suivi de deux espaces et Fournisseurs précède les quatre coûts
- **AND** les quatre coûts suivent les bords et largeurs du dernier groupe de coûts du tableau des itérations
- **AND** Raisonnement précède la colonne LLM, dont le nom de modèle occupe le reste sans retour à la ligne
- **AND** un tarif par type indisponible reste vide

#### Scenario: Tarif par identifiant observé

- **WHEN** CAB dispose de l’identifiant natif du modèle d’un codeur ou d’un orchestrateur
- **THEN** le tableau Agents affiche les tarifs d’entrée, de sortie, de lecture et d’écriture du cache depuis l’entrée exacte de ce fournisseur dans le catalogue. Chaque cellule affiche le nombre arrondi à quatre décimales avec une virgule, sans suffixe monétaire ni mention du million
- **AND** un tarif nul s’affiche avec sa valeur zéro
- **AND** une correspondance ambiguë ou incompatible avec le fournisseur observé laisse les tarifs vides
- **AND** les montants de coût observés restent des données distinctes des tarifs du catalogue

### Requirement: Coûts des passages calculés en direct

CAB MUST calculer le montant en dollars par rôle et catégorie du passage à partir des tokens natifs déclarés et du tarif catalogue par million du modèle et du fournisseur applicables. CAB MUST stocker les montants par RUN et passage dans `sessions.token_costs`. Le chargement du tableau Cycle et du bloc de coûts de l’étape MUST lire cette projection persistée. Electric MUST signaler toute mise à jour de cette projection via le RUN. Les montants affichés dans Cycle et son récapitulatif MUST être rendus avec une virgule et exactement quatre décimales, arrondies au plus près, sans suffixe monétaire.

#### Scenario: Modèles successifs dans un même passage
- **WHEN** CAB observe plusieurs réglages de modèle successifs pour un rôle dans un passage
- **THEN** le premier segment commence au début exact du passage, chaque changement termine le segment précédent et commence le suivant, et le dernier se termine à la fin exacte du passage
- **AND** un modèle qui revient après un autre reste une ligne distincte
- **AND** le tableau Agents conserve les quatre colonnes tarifaires alignées sur les colonnes de coût du tableau Cycle.

#### Scenario: Montant de plusieurs modèles
- **WHEN** des mesures de tokens appartiennent à différents segments
- **THEN** CAB répartit les tokens déclarés pour chaque catégorie au prorata de la durée des segments du rôle, applique le tarif de chaque segment et arrondit seulement la somme avant de l’enregistrer et de la diffuser via Electric
- **AND** une catégorie reste sans montant si des tokens positifs rencontrent un segment de durée positive dont le tarif est indisponible, tandis que zéro token déclaré produit un montant nul.

#### Scenario: Publication déjà effectuée

- **WHEN** un passage rattache une livraison existante et attend la validation de l’agent
- **THEN** CAB MUST mesurer ce passage jusqu’à sa validation, en préservant la date et les preuves du rattachement
- **AND** pour une ancienne fenêtre nulle, la projection du coût MUST utiliser exclusivement les événements d’ouverture et de validation concordants du même passage, sans modifier les dates scellées ni les tokens natifs

### Requirement: Garde-fou de télémétrie par passage

CAB MUST vérifier les modèles et compteurs natifs par rôle et passage. Un temps agent alloué, même inférieur à une seconde, avec un modèle manquant ou aucun compteur positif MUST être signalé. CAB MUST conserver une preuve du signalement. Les valeurs inconnues restent distinctes de zéro.

#### Scenario: Observer plusieurs passages
- **WHEN** les réglages natifs sont applicables à plusieurs passages
- **THEN** CAB utilise l’historique complet des réglages pour chacun d’eux.

#### Scenario: Demander les mesures manquantes
- **WHEN** le passage terminé a du temps agent alloué et des mesures manquantes
- **THEN** CAB vérifie de nouveau la projection puis adresse une seule relance par passage et rôle à la session native disponible
- **AND** la relance demande de vérifier les sources et de signaler les limites de la collecte, sans fabriquer ni transférer les compteurs d’une autre étape
- **AND** un RUN clôturé ou une session sans canal disponible conserve un diagnostic visible.

#### Scenario: Compteurs obligatoires en Implémentation
- **WHEN** l’agent demande la validation d’Implémentation avec du temps agent alloué et aucun compteur natif positif rattaché au passage
- **THEN** CAB garde l’étape en attente et enregistre immédiatement une relance
- **AND** une mesure native positive rattachée au passage permet de reprendre la validation.

### Requirement: Somme des durées du tableau Actions

Pour un passage aux bornes connues, la somme affichée dans Actions MUST égaler sa durée totale. Un chevauchement compte une fois et les périodes restantes apparaissent comme temps hors actions enregistrées.

#### Scenario: Ventiler une étape terminée
- **WHEN** des actions se chevauchent ou laissent des intervalles vides
- **THEN** CAB répartit les dixièmes affichés entre les actions et le temps hors actions pour obtenir exactement le total de l’étape
- **AND** les bornes natives des actions restent accessibles.

### Requirement: Précision des coûts par catégorie de tokens

CAB MUST arrondir le coût agrégé au dix-millième après le prorata, puis persister le résultat. Les montants et tarifs affichés MUST conserver quatre décimales, sans suffixe.

#### Scenario: Coût inférieur au centime
- **WHEN** le montant calculé s’arrondit à 0,0029
- **THEN** le tableau Cycle et son récapitulatif affichent `0,0029`.

### Requirement: Bases tarifaires exclusives pour les tokens

CAB MUST laisser les journaux natifs intacts et valoriser les catégories facturables selon la sémantique native de l’agent. Le compteur de raisonnement inclus dans les sorties MUST NOT être valorisé une deuxième fois.

#### Scenario: Entrées Codex avec cache
- **WHEN** les compteurs Codex distinguent le total d’entrée, les lectures et les écritures du cache
- **THEN** CAB soustrait les lectures et les écritures du total avant d’appliquer le tarif d’entrée et valorise chaque catégorie de cache à son tarif.

#### Scenario: Entrées OpenCode déjà exclusives
- **WHEN** les compteurs OpenCode présentent les entrées et le cache comme des catégories exclusives
- **THEN** CAB valorise chaque compteur directement.
- **AND** CAB ajoute le raisonnement à la sortie textuelle quand OpenCode expose deux compteurs de sortie exclusifs.

#### Scenario: Base tarifaire incomplète ou incohérente
- **WHEN** une catégorie nécessaire au calcul est inconnue ou que les sous-compteurs Codex dépassent le total
- **THEN** le coût concerné reste inconnu et les compteurs bruts restent consultables.

### Requirement: Coûts et Agents dans le résumé du cycle

Le Résumé d'un RUN MUST afficher chacun des quatre coûts sous le compteur correspondant pour l’ensemble des cycles du RUN, avec les deux-points alignés. Le récapitulatif MUST se terminer par le coût total, tous rôles et catégories applicables compris. Les montants MUST être présentés avec quatre décimales et une virgule.

#### Scenario: Lire la durée totale et les coûts alignés

- **WHEN** le récapitulatif de tous les cycles est affiché
- **THEN** le récapitulatif unique suit le titre « Les 12 étapes du cycle » et son séparateur vertical
- **AND** le texte « Durée : » suit « Totale de tous les cycles : » et précède la durée
- **AND** chaque coût et son compteur restent alignés lors d’un retour à la ligne.

#### Scenario: Consulter les itérations et leur état

- **WHEN** le tableau « Itération du cycle des 12 étapes » est affiché
- **THEN** sa première colonne s’intitule « Itérations »
- **AND** la colonne Coût précède immédiatement État et présente le coût total de l’itération avec quatre décimales
- **AND** la colonne État affiche la coche verte, l’avertissement ou l’indicateur en cours selon l’état
- **AND** chaque pictogramme porte un libellé accessible et aucun texte d’état n’est affiché dans la cellule.

#### Scenario: Consulter le total et les coûts par itération

- **WHEN** des montants existent pour les passages des itérations
- **THEN** les quatre colonnes de coûts suivent les quatre compteurs par rôle dans Itérations du cycle
- **AND** le Résumé cumule les montants enregistrés, un coût manquant pour un compteur observé rend le cumul concerné indisponible, et un montant nul est affiché comme zéro.

#### Scenario: Cumuler les passages de chaque étape dans le Résumé

- **WHEN** une étape du RUN possède plusieurs passages
- **THEN** son bloc dans le Résumé affiche la durée, les quatre compteurs et le coût total cumulés sur tous ses passages
- **AND** les mesures indisponibles sont signalées et les valeurs nulles observées restent visibles
- **AND** les onglets détaillés affichent leur propre cumul de durée et de coût.

#### Scenario: Lire et actualiser le coût d’une itération

- **WHEN** CAB calcule le coût d’une itération active ou historique
- **THEN** PostgreSQL conserve la somme des coûts de tokens applicables à cette itération
- **AND** un coût inconnu reste indisponible et un total observé nul s’affiche comme zéro
- **AND** la lecture initiale utilise le coût enregistré et Electric propage ses changements sans rechargement.

#### Scenario: Consulter les périodes de modèle

- **WHEN** des modèles sont observés pendant une itération
- **THEN** « LLM par itération du cycle des 12 étapes » suit le tableau des itérations
- **AND** sa première colonne s’intitule « Itérations » et Raisonnement et LLM suivent immédiatement Fournisseurs
- **AND** les quatre tarifs ont les mêmes bords et largeurs que le dernier groupe de coûts d’Itérations du cycle.

#### Scenario: Regrouper les observations d’un LLM dans un cycle

- **WHEN** douze périodes du même cycle ont le même rôle, LLM, raisonnement, fournisseur et tarifs, y compris si elles sont espacées
- **THEN** le Résumé affiche une seule ligne avec le premier début et la dernière fin observée
- **AND** la fin reste vide si une période du groupe est encore ouverte
- **AND** des réglages différents apparaissent sur des lignes distinctes.

### Requirement: Suivi natif des compteurs de chaque tentative

CAB MUST ouvrir un suivi durable par rôle à chaque tentative exécutée, avec l'identité native liée au RUN, l'heure d'ouverture et la dernière observation disponible comme référence. CAB MUST exposer l'attente dès le début et actualiser l'état en autonomie. Une nouvelle tentative MUST avoir une preuve distincte.

#### Scenario: Ouverture sans relevé nouveau

- **WHEN** CAB ouvre une étape exécutée
- **THEN** le Résumé et l'étape affichent l'attente par rôle jusqu'à la première mesure attribuée.
- **AND** le chemin nominal ne demande aucune déclaration de compteurs à l'agent.

#### Scenario: Validation et relevé tardif

- **WHEN** la validation de l'étape arrive avant le relevé correspondant
- **THEN** CAB conserve l'attente et réexamine les preuves au fil de la collecte.
- **AND** CAB rattache le relevé une seule fois lorsque la preuve native identifie un passage et un rôle uniques.
- **AND** un contrôle d'Implémentation exigeant des compteurs conserve sa barrière.

#### Scenario: Attribution indéterminée

- **WHEN** la collecte atteste une activité dont la mesure par passage ne peut être prouvée
- **THEN** CAB indique l'attribution indéterminée et son motif et conserve les mesures aux niveaux attestés.

#### Scenario: Zéro et étape vacante

- **WHEN** un compteur décrit par la source vaut zéro
- **THEN** CAB affiche zéro comme valeur observée.
- **AND** l'étape Vacante reste non exécutée.

#### Scenario: Relire une tentative suivie

- **WHEN** le Résumé ou le détail d’étape est demandé pour une tentative de tout projet
- **THEN** CAB MUST retourner un seul état par rôle, avec la mesure persistée si elle existe, ou l’attente prévue à l’ouverture.
- **AND** un passage historique sans suivi reste consultable.

### Requirement: Coûts cumulés dans le bloc des étapes

Dans les douze onglets d’étape, le bloc avant Cycle MUST présenter durées, tokens et coûts en trois colonnes équilibrées lorsque la largeur le permet. Une séparation verticale MUST délimiter les groupes de tokens et de coûts. Chaque coût MUST cumuler les passages de l’étape par catégorie et par rôle, selon le même périmètre que les compteurs.

#### Scenario: Plusieurs passages et coûts distincts

- **WHEN** plusieurs passages exécutés ont des montants, y compris des passages annulés après exécution
- **THEN** le bloc additionne ces montants par type de token et par rôle.
- **AND** le tableau Cycle continue d’afficher chaque coût par passage.

#### Scenario: Coût indisponible

- **WHEN** un compteur mesuré a un coût indisponible ou qu'aucun montant n'existe pour la catégorie
- **THEN** le bloc affiche un tiret.
- **AND** une somme connue et nulle est affichée avec quatre décimales.

#### Scenario: Écran étroit

- **WHEN** les trois colonnes ne tiennent plus dans le bloc
- **THEN** elles sont empilées avec une séparation horizontale et restent accessibles.

### Requirement: Périmètre des coûts et compteurs du cycle

CAB MUST limiter les compteurs et les coûts du cycle aux passages exécutés. Les passages Vacante, sautés et non demandés MUST être exclus même s'ils portent des mesures historiques. CAB MUST conserver les mesures natives et masquer uniquement leur projection dans le cycle.

#### Scenario: Mesures historiques sur un passage non exécuté

- **WHEN** une mesure historique se trouve sur un passage non exécuté
- **THEN** elle est exclue des compteurs et des coûts affichés pour le passage, l'étape, le cycle et leurs cumuls.
- **AND** l'absence de coût sur ce passage ne rend aucun des coûts exécutés indisponible.

### Requirement: Nettoyage vérifié avant Publication

CAB MUST vérifier à l’étape Nettoyage les fichiers temporaires et les
ressources de tous les tests du RUN, quelle que soit leur issue. La
publication MUST attendre la restitution prouvée et conserver les reçus
durables. Un résultat indéterminé MUST conserver ses protections. CAB MUST
ouvrir ce nettoyage à l’étape 10 du profil prévu et remettre un inventaire
Git filtré en lecture seule.

#### Scenario: Fichier suspect dans le projet

- **WHEN** le codeur identifie un candidat à la suppression dans l’inventaire
- **THEN** il soumet le chemin et son motif au développeur pour validation avant suppression
- **AND** la collecte CAB préserve les fichiers du projet et exclut les chemins protégés

#### Scenario: Ancienne étape Vacante

- **WHEN** un RUN conserve le profil historique avec une étape 10 Vacante
- **THEN** CAB conserve le libellé et la validation vide de ce passage

#### Scenario: Ressource de test encore présente

- **WHEN** l’atelier, un processus ou une ressource réservée par un test subsiste ou que son état demeure indéterminé
- **THEN** CAB MUST refuser la validation du Nettoyage et la Publication jusqu’à restitution vérifiée

#### Scenario: Nouveau test après Nettoyage

- **WHEN** le RUN revient aux vérifications après une validation du Nettoyage
- **THEN** CAB MUST exiger un nouveau Nettoyage avant Publication

#### Scenario: Requalification après un retrait d’archive

- **WHEN** un retrait validé dans le RUN change la révision qualifiée
- **THEN** CAB MUST vérifier le reçu du retrait et requalifier les contrôles du même RUN sur la révision résultante avant de retirer son atelier
- **AND** CAB MUST retenir le passage suivant si une preuve est absente, périmée ou indéterminée

#### Scenario: Reprendre avec un atelier déjà retiré

- **WHEN** un RUN dont le retrait a été vérifié doit requalifier ses preuves et que son atelier a déjà été supprimé
- **THEN** CAB MUST permettre de recréer l’atelier et relancer les seuls contrôles prévus pour ce RUN
- **AND** un parcours TED Web reporté MUST vérifier les mêmes ressources servies, les sources reportées, l’adaptateur et les versions effectives avant de renouveler sa preuve
- **AND** CAB MUST conserver le retrait existant sans le réémettre et ne modifier aucune ressource active pendant la requalification

### Requirement: Dernier passage dans les blocs du Résumé

Dans le sous-onglet Résumé du cycle de la session, CAB MUST afficher les mesures du dernier passage de chaque étape observée à la suite du bouton de l’étape.

#### Scenario: Compteurs du dernier passage

- **WHEN** le dernier passage de l’étape est disponible
- **THEN** CAB affiche à la suite du bouton la durée sans libellé, une barre verticale, les compteurs Te, Ts, Tr et Tw séparés par des points médians, puis une barre verticale et le coût total du passage suivi du signe dollar
- **AND** CAB omet le libellé « Compteurs mesurés » et conserve les diagnostics de mesure en attente ou indéterminée
- **AND** le mode piloté identifie les compteurs par rôle et affiche un seul coût total pour le passage
- **AND** une mesure indisponible affiche un tiret

### Requirement: Cumul des itérations dans chaque onglet d’étape

CAB MUST afficher, après le titre de chaque étape observée et son séparateur vertical, une seule ligne « Totale de toutes les itérations de cette étape » comportant la durée et le coût cumulés. Le pictogramme près du titre représente le dernier état observé. Les durées, compteurs de tokens par rôle et catégorie et coûts du bloc à trois colonnes MUST cumuler tous les passages de cette étape. CAB MUST omettre les lignes de suivi par cycle avec « Compteurs mesurés ».

#### Scenario: Consulter une étape qui possède plusieurs passages

- **WHEN** une étape possède plusieurs passages
- **THEN** les deux valeurs après le titre sont la durée cumulée et le coût total en dollars
- **AND** les compteurs de tokens figurent dans le bloc à trois colonnes
- **AND** le libellé « Dernier Cycle de cette étape » est absent
- **AND** les diagnostics de mesure en attente ou indéterminée restent visibles.

#### Scenario: Étape sans passage

- **WHEN** une étape ne possède aucun passage
- **THEN** l’en-tête affiche le titre seul.

### Requirement: Coût total persisté des itérations d’une étape

La première colonne de « Itérations de l’étape » et de « LLM par itérations de l’étape » MUST s’intituler « Itérations ». Dans « Itérations de l’étape », la colonne Coût MUST précéder immédiatement État. PostgreSQL MUST conserver la somme des coûts applicables à un passage, pour tous les rôles et catégories. La lecture initiale MUST utiliser cette valeur et Electric MUST propager ses changements sans rechargement.

#### Scenario: Consulter et actualiser un passage

- **WHEN** un coût calculable est disponible, y compris pour un passage historique
- **THEN** le tableau affiche le montant enregistré avec une virgule et quatre décimales
- **AND** un montant observé nul affiche zéro et un montant inconnu affiche un tiret
- **AND** une modification du coût persisté actualise le détail de la session.

### Requirement: Projection sans verrou fort sur les identités de session

CAB MUST sérialiser les modifications de la projection des mesures. Ses verrous sur les lignes de session et de RUN MUST rester compatibles avec les verrous de référence étrangère PostgreSQL.

#### Scenario: Enregistrement concurrent de la projection et de l’étape

- **WHEN** une projection détient un verrou d’écriture sur une session ou un RUN
- **THEN** une transaction concurrente peut y établir une référence étrangère
- **AND** les autres écritures des mêmes valeurs restent sérialisées.

### Requirement: Préservation du résultat d’un contrôle local démarré

Un échec PostgreSQL pendant l’enregistrement du démarrage d’un contrôle local MUST laisser le collecteur attendre l’exécuteur et préserver le résultat réellement observé.

#### Scenario: Erreur SQL après lancement

- **WHEN** le processus existe et que l’enregistrement de sa trace de démarrage échoue
- **THEN** CAB conserve le diagnostic et enregistre le code de sortie et la sortie réellement observés dans le reçu de la même demande
- **AND** CAB ne relance pas le contrôle.

### Requirement: Réconciliation d’un contrôle d’archivage après redémarrage

CAB MUST pouvoir constater, sur autorisation administrative, l’arrêt sans résultat d’un contrôle local d’archivage enregistré en UNKNOWN après une erreur PostgreSQL.

#### Scenario: Exécuteur d’un démarrage antérieur

- **WHEN** le RUN, la tentative, la commande, les empreintes et l’identité de l’exécuteur sont vérifiés et que le noyau a redémarré
- **THEN** CAB conserve le reçu et son empreinte, puis enregistre un constat distinct d’arrêt avec résultat indisponible
- **AND** une nouvelle vérification est nécessaire sur la révision applicable.

#### Scenario: Preuve insuffisante ou autre effet actif

- **WHEN** une identité diverge, le noyau est le même, un reçu attend sa récupération ou une autre opération est encore active
- **THEN** CAB conserve la protection du résultat.

### Requirement: Entrée hors cache dans les vues du cycle

Les vues et cumuls du cycle MUST présenter dans `Te` les tokens d’entrée non
relus dans le cache, par rôle. Les compteurs natifs associés et les bases
tarifaires MUST rester disponibles pour les traitements qui les utilisent.

#### Scenario: Les lectures Codex dépassent l’entrée hors cache

- **WHEN** Codex rapporte 10 000 tokens d’entrée, 8 000 lectures et 500 écritures dans le cache
- **THEN** CAB affiche 2 000 dans `Te`, 8 000 dans `Tr` et 500 dans `Tw`
- **AND** CAB applique le tarif d’entrée à 1 500 tokens.

#### Scenario: Une mesure Codex est incomplète

- **WHEN** une mesure Codex d’un groupe ne fournit pas une paire cohérente d’entrée brute et de lectures du cache
- **THEN** l’entrée hors cache du groupe reste inconnue pour ce rôle.

#### Scenario: Entrée OpenCode

- **WHEN** OpenCode fournit son compteur d’entrée distinct des lectures du cache
- **THEN** CAB utilise cette valeur dans `Te` sans déduire les lectures.

### Requirement: Report des modifications TED revues

Le report vers les sources d'un RUN TED qualifié SHALL dépendre de la réussite des essais sur le consommateur actif de l’hôte attesté dans le reçu et de l'acceptation de la revue portant sur le même état du déploiement. CAB SHALL vérifier que les sources reçoivent le diff revu sans dérive concurrente. Le report intervient avant la publication si elle fait partie du RUN.

#### Scenario: Report après revue

- **WHEN** les essais hôte et la revue acceptent le même état et que les bases sont toujours conformes
- **THEN** toutes les modifications source du périmètre TED validé sont reportées

#### Scenario: Refus du report sans preuve du consommateur actif

- **WHEN** la qualification provient seulement d’une copie privée ou d’un atelier
- **THEN** CAB MUST conserver la preuve de cette qualification et refuser le report TED actif et la publication qui en dépend

### Requirement: Alignement final des versions TED

Dans un nouveau RUN, TED MUST vérifier que la version source et la version
du déploiement sont présentes et identiques au prévol, à la validation de la
qualification et immédiatement avant le report. TED MUST refuser l’effet si
l’égalité ne tient plus et MUST conserver la protection des artefacts
installés et les preuves de la révision qualifiée.

#### Scenario: Report TED sans publication

- **WHEN** TED qualifie puis reporte les fichiers autorisés avec des versions égales
- **THEN** le report et la clôture MUST NOT modifier la version source ni celle du déploiement

#### Scenario: Écart avant le report

- **WHEN** une version diverge ou manque entre la qualification et le report
- **THEN** CAB MUST refuser le report avant toute écriture dans les sources

#### Scenario: Publication versionnée après TED

- **WHEN** GIT, GITF, CICD ou CICDF impose un changement de version après le report
- **THEN** la publication applique sa propre politique de versionnage
- **AND** la clôture TED MUST NOT écrire la version du déploiement ou des sources

#### Scenario: Incrément avec ou sans livraison

- **WHEN** un RUN antérieur reprend une transition de version TED déjà entamée
- **THEN** CAB poursuit uniquement la transition enregistrée selon le cadrage d’origine

#### Scenario: Conservation sous NV ou reprise

- **WHEN** un RUN antérieur a été cadré avec l’ancien alignement TED
- **THEN** CAB MUST reprendre la même transition sur ses preuves et refuser une valeur étrangère

### Requirement: Exclusion des résidus de test des livraisons

CAB MUST contrôler l’arbre Git candidat entier et les chemins des artefacts
produits avant leur publication. Les profils navigateur et les racines
temporaires connues MUST être exclus des livraisons. Le retrait Git autorisé
d’entrées déjà suivies MUST préserver leurs fichiers de travail.

#### Scenario: Profil déjà présent ou réintroduit

- **WHEN** le candidat final contient un ancien profil suivi ou un nouveau profil de test
- **THEN** CAB MUST refuser la publication et retourner le diagnostic expurgé

### Requirement: Nettoyage avant clôture des revalidations

Une revalidation RCAM ou RCAMP MUST exécuter ses essais dans l’atelier CAB
sous /tmp et obtenir un reçu valide à l’étape 10 Nettoyage avant sa
clôture. L’audit MUST conserver l’archive, qualifier ses écarts sur preuves
et garder les reçus des essais échoués.

#### Scenario: Échec d’un essai connu

- **WHEN** une commande d’audit échoue avec un état terminal et que ses effets sont vérifiés
- **THEN** CAB MUST permettre le Nettoyage et conserver l’échec comme constat d’audit

#### Scenario: Effet incertain ou atelier encore utilisé

- **WHEN** un effet de test reste indéterminé ou qu’une restitution manque
- **THEN** CAB MUST empêcher de valider le Nettoyage et de clore la revalidation

#### Scenario: Archive avec résultat historique partiel

- **WHEN** l’audit vise une archive identifiable dont des tâches historiques restent ouvertes
- **THEN** CAB MUST permettre l’audit et le Nettoyage en conservant l’état des tâches

### Requirement: Réservations exclusives par tentative d’étape

Pour les nouveaux RUN du profil par tentative, CAB MUST acquérir en bloc les chemins à écrire et les ressources exclusives déclarés à l’ouverture, avant l’exécution des travaux. CAB MUST refuser un usage exclusif hors du lot courant. Un changement du lot MUST ouvrir une nouvelle tentative dans le mandat approuvé. Les écritures soumises au gel de Publication et de Clôture MUST rester interdites selon leur contrat.

#### Scenario: Transition avec ressource concurrente

- **WHEN** une tentative validée peut être restituée et la suivante demande une ressource occupée
- **THEN** CAB restitue les réservations de la tentative sortante, maintient la prochaine en attente et ne conserve aucun lot partiel

#### Scenario: Retour ou redémarrage

- **WHEN** une tentative est remplacée après terminaison de ses effets
- **THEN** CAB rend ses baux et contrôle le lot de la nouvelle tentative, y compris une ressource précédemment utilisée

#### Scenario: Banc de test ou déploiement utilisé

- **WHEN** une tentative rend un banc utilisé ou un accès au déploiement TED
- **THEN** CAB vérifie les preuves de nettoyage applicables et conserve les preuves et points de restauration requis
- **AND** un usage ultérieur du déploiement exige un nouveau bail et la vérification d’intégrité

#### Scenario: Ajouter des navigateurs à un RUN existant

- **WHEN** l’autorité du RUN demande explicitement Chromium ou Firefox sur le cadrage observé d’un passage d’implémentation ou de vérification encore ouvert à la reprise
- **THEN** CAB MUST ajouter les seules ressources navigateur approuvées au même RUN et produire un reçu idempotent sans transférer ni acquérir de bail
- **AND** CAB MUST acquérir les baux dans une nouvelle tentative selon les contrôles d’exclusion et de nettoyage existants
- **AND** CAB MUST refuser l’amendement si le cadrage a changé, si un effet reste indéterminé ou si la session a été gelée

#### Scenario: Restitution au scellement

- **WHEN** CAB peut confirmer la clôture de l’étape 12
- **THEN** il restitue sans notification les dernières réservations dans la transaction qui scelle la clôture
- **AND** un effet non réconcilié empêche le scellement

### Requirement: Action Changelog à l’ouverture de Publication

CAB MUST ouvrir le Changelog éditable en première Action de l’étape 11 de chaque nouveau RUN qui peut modifier un change de sources, quel que soit le prompt, le mandat ou l’effet de livraison. CAB MUST décider à partir de la version et du périmètre Git admissible si le fichier doit être écrit. CAB MUST limiter la réservation du fichier racine au codeur et au passage actif de cette Action. CAB MUST vérifier la structure, les dates et l’index du RUN avant de mettre la publication en file.

#### Scenario: Incrément avec publication autorisée
- **WHEN** le RUN doit publier une version incrémentée
- **THEN** le fichier commence par `# Historique des versions` et le nouveau titre de version se place au-dessus des blocs en attente
- **AND** CAB vérifie le contenu et l’intègre au commit de publication.

#### Scenario: Modification sans incrément
- **WHEN** le RUN conserve la version et contient au moins un fichier source modifié admissible
- **THEN** CAB exige, sous le titre principal et avant la dernière version, un bloc `    - AAAA-MM-JJ-HH-MM - NOM-DU-CHANGE` suivi d’au moins une entrée `        * description`
- **AND** CAB prévoit la création du fichier si nécessaire, y compris si le RUN ne publie pas.

#### Scenario: Version et sources inchangées
- **WHEN** aucun incrément ni changement de source admissible n’est observé
- **THEN** CAB consigne l’Action sans écriture ni réservation du fichier.

#### Scenario: Réservation et résultat non conformes
- **WHEN** une réservation est tentée hors de l’Action Changelog active ou que le fichier ou son index diverge
- **THEN** CAB refuse la réservation ou la mise en file et conserve les preuves de la tentative.

#### Scenario: Titre selon la publication d’artefacts
- **WHEN** la nouvelle version a un plan qui construit et publie au moins un artefact
- **THEN** CAB exige le titre `## VERSION - AAAA-MM-JJ-HH-MM - Publié`
- **AND** CAB vérifie le plan de publication avant tout effet.

#### Scenario: Git seul et publication d’artefacts différée
- **WHEN** la nouvelle version est publiée uniquement dans Git ou que la publication des artefacts est différée
- **THEN** CAB exige le titre `## VERSION - AAAA-MM-JJ-HH-MM`
- **AND** les sections historiques dans les deux formats restent admissibles.

#### Scenario: Répertoire direct ou worktree isolé
- **WHEN** la Publication attend le journal indexé d’un RUN
- **THEN** CAB réserve et contrôle le journal dans le répertoire d’écriture du RUN
- **AND** CAB vérifie le journal du worktree contre l’index de session même si le journal du dépôt principal diffère.

#### Scenario: Modifier un change sans livraison

- **WHEN** un RUN a modifié les sources d’un change et n’a aucun mandat de livraison
- **THEN** l’étape 11 vérifie un bloc daté et les descriptions rédigées dans le Changelog des sources
- **AND** le traitement du Changelog n’autorise aucun commit ni envoi

#### Scenario: Plan Changelog après un rapprochement attesté

- **WHEN** la reprise d’un RUN a rapproché son brouillon avec le journal d’une livraison attestée du projet
- **THEN** CAB MUST recalculer le plan du Changelog à partir de cette preuve et vérifier l’historique rapproché, même si la liste des chemins admissibles reste identique
- **AND** CAB MUST refuser l’utilisation d’un plan antérieur à la preuve de rapprochement

#### Scenario: Livraison ultérieure avant clôture

- **WHEN** une autre livraison attestée du projet fait avancer le journal d’un RUN déjà rapproché qui conserve sa version
- **THEN** CAB MUST permettre un nouvel aperçu de rapprochement sur le même RUN et vérifier les reçus, la progression de tête et le brouillon exact
- **AND** CAB MUST renouveler les preuves courantes avant clôture, sans répéter la livraison, le retrait ou le déploiement déjà attestés

#### Scenario: Brouillon réconcilié après expiration du bail et avance de la branche

- **WHEN** le même RUN présente une preuve de reprise du brouillon et de l’historique publié sur la tête courante
- **THEN** CAB MUST valider que le journal candidat conserve les deux contributions, rattacher le plan à la tête attestée et conserver l’identifiant du brouillon
- **AND** un changement du brouillon, de l’historique ou de la tête MUST invalider l’aperçu avant toute publication

### Requirement: Rédaction assistée et reprise du journal
Le LLM MUST rédiger à partir du diff et des preuves et consulter les spécifications archivées si nécessaire. CAB MUST conserver la preuve de la même tentative et MUST refuser toute publication sur preuve absente ou divergente.

#### Scenario: Journal historique hors format
- **WHEN** une écriture est nécessaire et que le fichier existant est hors format
- **THEN** CAB demande au LLM sa remise en conformité avec conservation des informations historiques établies.

### Requirement: Réservation Changelog après passage Nettoyage
CAB MUST permettre la réservation interne du seul `CHANGELOG.md` racine lorsque l’Action Changelog ouvre sa tentative de Publication après un Nettoyage réussi et validé. Les autres réservations MUST rester interdites après Nettoyage.

#### Scenario: Première ouverture ou reprise de Publication
- **WHEN** la prochaine tentative d’ouverture de l’Action Changelog exige une écriture et que le passage Nettoyage a été validé
- **THEN** CAB réserve `CHANGELOG.md` pour la session propriétaire du RUN sur cette tentative.

#### Scenario: Réservation invalide après Nettoyage
- **WHEN** une demande ordinaire, un autre fichier ou une tentative divergente demande une réservation, ou que le Nettoyage reste en attente ou incertain
- **THEN** CAB refuse la réservation sans modifier l’index ni les reçus de publication.

### Requirement: Passage Publication avant validation du Changelog
CAB MUST ouvrir le passage Publication de la tentative avant d’enregistrer son Action Changelog, sans lancer l’envoi. CAB MUST rattacher la validation au même passage et conserver le brouillon conforme lors d’une reprise du même périmètre et de la même version, avec une sélection des sources recalculée.

#### Scenario: Journal prêt et publication en attente
- **WHEN** la Publication attend l’Action Changelog et le codeur fournit le journal indexé
- **THEN** CAB valide l’Action dans son passage avant de mettre la livraison en file.

#### Scenario: Reprise après qualification de nouvelles sources
- **WHEN** une nouvelle tentative reprend le même périmètre et la même version après un changement de la sélection des sources
- **THEN** CAB conserve les horodatages du brouillon conforme et contrôle la nouvelle sélection avant envoi.

### Requirement: Preuve de restitution du Changelog publié
CAB MUST accepter le reçu d’Action Changelog et le commit de la livraison vérifiée pour restituer la réservation de Publication après le retrait normal de l’index. Le reçu, le RUN, la version, la révision, le commit et les octets du changelog MUST concorder. Une divergence MUST conserver les protections.

#### Scenario: Retrait vérifié de l’index avant la Clôture
- **WHEN** la Publication est validée, la livraison est terminée et CAB a vérifié le retrait de l’index du RUN
- **THEN** CAB compare l’empreinte du journal écrite dans l’Action au blob du commit et au fichier local avant de restituer la réservation.

#### Scenario: Preuves manquantes ou divergentes
- **WHEN** le reçu n’est pas concordant, le retrait reste indéterminé ou le fichier local a changé après la publication
- **THEN** la Clôture conserve le refus associé aux preuves manquantes et ne reconstitue aucun état de l’index.

### Requirement: Refonte structurelle du Changelog avant Publication
CAB MUST contrôler le changelog en entier. CAB MUST refuser les titres, blocs de change et copies de journal encapsulés dans des puces. L’Action MUST indiquer les lignes fautives et la structure attendue et MUST rester ouverte jusqu’à la validation du document et de son index.

#### Scenario: Journal reproduit sous forme de puces
- **WHEN** le fil historique contient des titres ou un journal recopiés dans un bloc de modifications
- **THEN** CAB demande la refonte du document entier et une nouvelle soumission sur la même tentative
- **AND** l’ajout d’une nouvelle version correctement formée ne lève pas le refus.

#### Scenario: Refonte soumise
- **WHEN** un brouillon restructuré est soumis
- **THEN** CAB le compare à l’inventaire initial du RUN avant indexation et validation
- **AND** les versions, les changements identifiables, les dates établies et leurs descriptions sont conservés sans fabrication d’horodatage.

### Requirement: Frontière Git de l’étape Publication

Pour les nouveaux RUN à douze étapes, CAB MUST réserver l’indexation de livraison des fichiers de session, le commit et la publication à l’étape 11. Aux étapes de travail, CAB MUST conserver les preuves d’écriture et de qualification. L’archivage MUST précéder la sélection des chemins finaux à indexer. La Clôture MUST conserver les rapports de ce RUN localement. Les RUN déjà ouverts conservent leur profil enregistré.

#### Scenario: Nouveau change déplacé pendant l’archivage
- **WHEN** les fichiers d’un change neuf sont écrits, qualifiés puis archivés à l’étape 9
- **THEN** CAB MUST refuser l’indexation de livraison avant l’étape 11 et exposer les chemins finaux qualifiés.
- **AND** la publication MUST attendre que ces chemins soient indexés et vérifiés.

#### Scenario: Demande anticipée de commit ou de publication
- **WHEN** un effet Git de session est demandé avant ou après le passage actif de Publication
- **THEN** CAB MUST refuser son admission et conserver les preuves existantes.

### Requirement: Réconciliation des tentatives de Publication

CAB MUST annuler une tentative de Publication remplacée avant livraison et son Changelog encore ouvert. Chaque opération de livraison MUST être rattachée à la référence de passage du reçu. CAB MUST refuser la réconciliation lorsque les preuves divergent.

#### Scenario: Nouveau passage après un Changelog en attente
- **WHEN** une tentative encore en attente du Changelog est remplacée sans effet de livraison
- **THEN** CAB MUST fermer le passage et son Changelog avec l’état Annulé et ouvrir une tentative distincte.
- **AND** les opérations de la nouvelle livraison MUST apparaître sous cette nouvelle tentative.

#### Scenario: Divergence historique sur un RUN clôturé
- **WHEN** un administrateur autorisé confirme un aperçu lié à un reçu de livraison terminé
- **THEN** CAB MUST corriger les liens de chronologie établis par les preuves et préserver la clôture, la livraison et les reçus.

### Requirement: Chemins d’index déplacés vers une archive

CAB MUST utiliser la relocalisation vérifiée du change pour distinguer un ancien chemin indexé d’une modification admissible. L’indexation de session MUST être corrigée uniquement à Publication. Les empreintes doivent concorder et les chemins étrangers restent protégés.

#### Scenario: Nouveau fichier indexé sous son ancien chemin
- **WHEN** le fichier d’origine est absent, l’archive est corroborée et les deux contenus concordent
- **THEN** CAB MUST permettre de retirer l’entrée obsolète de l’index isolé et conserver le fichier archivé.
- **AND** CICDF MUST exclure l’ancien chemin indexé de sa capture des autres sessions.

### Requirement: Reprise de Publication sur preuves concordantes

CAB MUST permettre de reprendre une publication interrompue en préservant les écritures et les preuves. Une tentative devenue sans objet MAY être classée sur constat vérifiable, avec son état réel et la provenance des effets existants.

#### Scenario: Bail de Changelog expiré
- **WHEN** la tentative est reprise avec une preuve d’écriture concordante
- **THEN** CAB MUST permettre la réservation du Changelog au passage Publication et conserver les autres protections.

#### Scenario: Livraison déjà couverte et tentative sans effet
- **WHEN** une livraison vérifiée couvre une tentative interrompue
- **THEN** CAB MUST permettre de classer cette tentative sur preuves sans lui attribuer la livraison ni une validation manquante.

#### Scenario: Restitution après réconciliation
- **WHEN** une reprise quitte un passage dont le journal a déjà été réconcilié
- **THEN** CAB MUST restituer ce passage sur la preuve concordante du journal courant.

#### Scenario: Remédiation d’une livraison avec artefacts avant le premier envoi

- **WHEN** un reçu de livraison avec artefacts est ouvert en remédiation et que le candidat corrigé est qualifié
- **THEN** CAB MUST vérifier pour chaque forge vierge l’état de branche et de tag attesté à l’admission, y compris les références absentes
- **AND** CAB MUST vérifier les références du reçu pour chaque forge déjà livrée
- **AND** CAB MUST revalider ces preuves avant l’effet et refuser tout état divergent ou incertain
- **AND** la remédiation MUST conserver le reçu et ne publier que le candidat qualifié sur une forge encore vierge.

### Requirement: Concordance Git à la reprise de Publication

CAB MUST vérifier les différences d’index au regard du résultat à publier. Toute divergence qui pourrait écraser un changement concurrent MUST rester protégée.

#### Scenario: Entrée Git identique
- **WHEN** l’index commun a évolué mais contient la même entrée que la révision qualifiée
- **THEN** CAB MUST admettre cette concordance et conserver les autres entrées.

#### Scenario: Avancée compatible sur un worktree qualifié

- **WHEN** la tête cible descend de la base du worktree vérifié et que l’index commun correspond à cette tête ou au contenu qualifié
- **THEN** CAB MUST accepter la concordance et publier le diff Git sous NV si les chemins métier du diff sont identiques entre la base et la tête
- **AND** CAB MUST contrôler l’Action Changelog sur l’historique de la tête et conserver la version courante et les tags.

#### Scenario: Avancée divergente

- **WHEN** la branche n’est plus descendante, un chemin métier a changé ou l’index commun porte une autre entrée
- **THEN** CAB MUST conserver le RUN, son index et ses preuves, et refuser le commit sur la base divergente.

### Requirement: Versionnage CICD isolé dans le worktree
CAB MUST qualifier la version d’une livraison CICD isolée dans son worktree et transmettre la version attestée aux opérations de construction et de publication du paquet. CAB MUST réserver le project.env de la copie principale à Publication, n’aligner que PROJECT_VERSION après le commit local et refuser une divergence de configuration.

#### Scenario: Livraison depuis un worktree
- **WHEN** une livraison CICD a préparé ses versions publiques dans un worktree et utilise un commit gelé pour construire ses artefacts
- **THEN** CAB vérifie le reçu de préparation et utilise cette version pour construire et publier
- **AND** CAB aligne uniquement PROJECT_VERSION après le commit local et ne projette pas l’arbre publié dans la copie principale.

#### Scenario: Contrôle du Changelog isolé
- **WHEN** le Changelog est réservé et indexé pour l’Action de Publication d’un RUN isolé
- **THEN** CAB rapproche le Changelog de l’index du RUN dans son worktree.

#### Scenario: Reprise de la sélection de version
- **WHEN** la prochaine livraison CICD isolée sélectionne une version
- **THEN** CAB tient compte des versions déjà livrées par ce parcours.

#### Scenario: Interruption du contrôle de projection avant commit
- **WHEN** la version isolée est attestée et que CAB a prouvé l’absence de commit, de tag et d’effet de livraison en aval
- **THEN** CAB conserve le reçu initial et permet une reprise administrative autorisée après requalification du même RUN
- **AND** CAB reprend uniquement les étapes qui n’ont pas été lancées et protège la copie principale.

### Requirement: Versionnage CICDF à partir des sources qualifiées

Une livraison CICDF du cycle Publication MUST prendre sa version depuis les sources préparées et leurs reçus. CAB MUST réserver la configuration principale à Publication, préserver ses autres octets et aligner uniquement PROJECT_VERSION après le commit local.

#### Scenario: Construction avec la version attestée
- **WHEN** la version d’une publication CICDF est préparée et qualifiée
- **THEN** CAB vérifie le reçu de préparation et le digest de la configuration principale
- **AND** CAB transmet la version attestée au build du commit gelé et à la publication après alignement de la version déclarée.

#### Scenario: Ancienne copie locale d’une livraison sans projection
- **WHEN** une modification admissible figure dans le dossier de travail, l’index commun ou un index de session couvert par CICDF ou GITF
- **THEN** CAB MUST l’inclure dans la capture, quelles que soient son origine, sa date et sa ressemblance avec un état historique
- **AND** les protections des fichiers, des index concurrents et des effets incertains MUST continuer à s’appliquer.

#### Scenario: Livraison complète Git seule
- **WHEN** la capture intégrale est demandée sous GITF
- **THEN** CAB MUST appliquer les mêmes règles d’admissibilité qu’avec CICDF
- **AND** CAB ne génère ni ne publie d’artefact.

#### Scenario: Fichier de test suivi dans une livraison complète
- **WHEN** une modification ou une suppression admissible concerne une source de test suivie par Git
- **THEN** la capture et le commit complets CICDF et GITF MUST l’inclure, y compris lorsqu’elle figure dans l’index commun
- **AND** les artefacts temporaires de test restent exclus.

#### Scenario: Index encore ouvert d’un RUN clôturé

- **WHEN** la capture intégrale rencontre l’index isolé encore ouvert d’un RUN clôturé
- **THEN** CAB MUST exclure ses entrées propres de la capture et conserver l’index et ses preuves.
- **AND** CAB MUST continuer à examiner les sources de la copie de travail, l’index commun et les autres index admissibles.

#### Scenario: Interruption après préparation de la version et avant le commit

- **WHEN** la préparation et la projection de la version sont attestées, le commit est en attente ou marqué en cours sans effet Git et toutes les étapes aval restent vierges
- **THEN** CAB MUST accepter comme preuve d’arrêt du worker le reçu d’interruption corrélé à la livraison, au plan et à l’exécuteur, ou la disparition vérifiée de cet exécuteur
- **AND** CAB MUST revérifier sous verrou les preuves de version, d’index, de révision et de références avant de reprendre le commit de la même livraison sous autorité administrative
- **AND** CAB MUST conserver le reçu UNKNOWN d’origine et les preuves de préparation et de projection, et refuser le dispatch si un effet ou une divergence est observé.

#### Scenario: Livraison complète avec GIT ou GITF

- **WHEN** un RUN porte CICDF et aussi GIT ou GITF
- **THEN** CAB MUST préparer la version publique et proposer le périmètre projet avec les artefacts configurés
- **AND** CAB MUST refuser le périmètre change et conserver tous les mandats enregistrés
- **AND** les règles de capture, de protection et d’attestation CICDF MUST s’appliquer.

### Requirement: Préfixe des messages des agents CAB

Une fois le rattachement effectif et les mandats confirmés par CAB, l’agent direct ou piloté MUST ouvrir ses messages visibles par un seul crochet `[PROMPT - MANDATS]`, avec la procédure qui gouverne l’échange et les mandats confirmés dans l’ordre du reçu, sans doublon. En l’absence de code de prompt, il MUST afficher uniquement les mandats dans le crochet. Le suivi d’un mandat extérieur MUST réserver son affichage à son déclenchement attesté.

#### Scenario: Annoncer une tâche au nom de la procédure active

- **WHEN** la session SCM est rattachée et CAB confirme CAB, GIT, TED et NV
- **THEN** les messages commencent par `[SCM - CAB GIT TED NV]`
- **AND** une procédure consultée par référence ne modifie pas le prompt affiché

#### Scenario: Ajouter un mandat ou suivre une activation hors cycle

- **WHEN** CAB confirme un nouveau mandat ou atteste le déclenchement d’un mandat extérieur après la clôture
- **THEN** l’ajout au RUN apparaît dès le message suivant et le mandat extérieur apparaît uniquement pour son suivi confirmé

#### Scenario: Préfixe dès le premier message après un refus TED

- **WHEN** CAB retourne un refus attesté du prévol TED
- **THEN** la ligne qui annonce le refus et les messages suivants omettent TED du crochet et conservent les autres mandats dans l’ordre confirmé.
- **AND** la demande initiale et le reçu restent dans l’historique du RUN. Un verdict en attente ou indéterminé ne déclenche aucun retrait.

### Requirement: Étape du cycle dans les messages de l’agent

Dans un parcours à douze étapes, l’agent MUST faire suivre immédiatement le crochet de `Étape N/12 — Libellé` selon le profil enregistré et le passage concerné. Il MUST annoncer chaque début et retour selon les règles de transition. Dans un parcours sans ce cycle, il MUST omettre l’étape.

#### Scenario: Ouvrir ou reprendre un passage

- **WHEN** CAB ouvre l’Implémentation à l’étape 6 ou confirme un retour vers une étape antérieure
- **THEN** l’agent indique `Étape 6/12 — Implémentation` ou l’étape de retour avec son libellé enregistré

#### Scenario: Communiquer hors du cycle

- **WHEN** CAB confirme un parcours sans cycle à douze étapes ou suit une activation postérieure à la clôture
- **THEN** le crochet est suivi du texte sans indication d’étape

### Requirement: Restitution concise des résultats d’une tâche CAB

Avant la tâche suivante ou le bilan final, l’agent MUST résumer chaque action effectuée et chaque retour CAB observé depuis le dernier bilan en une ligne concise. La ligne MUST commencer par le symbole d’état, puis le crochet et l’étape applicable. L’agent MUST attribuer un retour tardif à sa tâche et à son passage d’origine et expliciter tout état ambigu.

#### Scenario: Signaler les résultats réalisés et ceux qui restent attendus

- **WHEN** une tâche ou une attente de résultats est restituée
- **THEN** la ligne commence par ✅ en cas de réussite attestée, ❌ en cas d’échec connu, ⚠️ en cas de repli, blocage ou effet indéterminé, ou ⏳ en cas d’attente identifiée
- **AND** la ligne de repli TED indique le motif du reçu et la portée du repli.

#### Scenario: Verdict du prévol TED

- **WHEN** CAB atteste l’acceptation ou le refus du prévol TED
- **THEN** le suivi du RUN présente une action « Prévol TED » au passage d’initialisation, sans doublon si le reçu est relu.
- **AND** l’agent affiche immédiatement une ligne « Prévol TED » avant la tâche suivante, avec le résultat et, en cas de repli, le motif et la cible des essais.

### Requirement: Report local vérifié du Changelog

CAB MUST vérifier le Changelog des sources contre le blob du commit validé. Si la copie principale contient une ancienne préimage attestée, CAB MUST reporter le seul journal sur preuves de la révision, du reçu d’étape 11 et des octets locaux. Une édition divergente MUST être conservée et signalée. CAB MUST distinguer la preuve du Changelog du report général du worktree.

#### Scenario: Reporter un journal depuis un worktree publié

- **WHEN** le Changelog a été validé à l’étape 11 et le commit vérifié contient ces octets
- **AND** la copie principale et son index permettent de prouver que le Changelog local n’a pas d’édition distincte
- **THEN** CAB reporte les octets du Changelog et journalise leur empreinte, même si d’autres sources restent en conflit

#### Scenario: Reprendre une Action Changelog à partir de l’historique attesté

- **WHEN** le journal du RUN est exactement une ancienne copie dont la provenance est établie
- **THEN** CAB prend l’historique du commit courant comme référence à l’étape 11
- **AND** il conserve la date et l’identité déjà fournies pour la même opération

#### Scenario: Préserver une édition locale distincte

- **WHEN** le Changelog local ou son index a une édition que les préimages attestées ne permettent pas d’identifier
- **THEN** CAB conserve les octets du fichier et expose l’état de son report séparément de la publication

### Requirement: Décompte d’étapes réalisées par RUN

CAB MUST compter les étapes distinctes du profil enregistré avec début et fin attestés. CAB MUST créditer chaque identifiant au plus une fois. Les tentatives ouvertes, annulées, échouées ou d’issue incertaine MUST rester exclues. CAB MUST conserver en PostgreSQL le nombre validé et le dénominateur du profil par RUN.

#### Scenario: Une même étape est terminée plusieurs fois

- **WHEN** CAB enregistre quatre tentatives terminées de la même étape
- **THEN** cette étape contribue une seule fois au nombre validé, y compris après restauration de la projection.

#### Scenario: Clôture historique partielle

- **WHEN** dix étapes distinctes sont terminées et qu’une clôture historique est attestée par sa seule borne de fin
- **THEN** le compteur est 10/12 et la dernière étape indiquée est Clôture.

#### Scenario: Validation et collecte statistique concurrentes

- **WHEN** la validation d’une étape et la collecte statistique de la même session native s’exécutent en parallèle
- **THEN** CAB MUST projeter la progression sur le RUN sans prendre un verrou d’écriture sur la session native
- **AND** CAB MUST conserver le décompte de chaque RUN et appliquer les conditions ordinaires de clôture.

### Requirement: Poursuite du même RUN après un constat de livraison sans effet

Après un constat FAILED_NO_EFFECTS sur une livraison durable, CAB MUST
indiquer le passage où reprendre le RUN. CAB MUST distinguer un candidat
courant d’un candidat à requalifier et conserver les preuves antérieures.
La nouvelle tentative MUST être corrélée à la livraison interrompue.

#### Scenario: Version et candidat conservés

- **WHEN** la qualification reste valide et la version de reprise est identique
- **THEN** CAB peut admettre une tentative de Publication corrélée au même reçu et au même RUN

#### Scenario: Révision à qualifier

- **WHEN** une preuve de qualification est devenue obsolète
- **THEN** CAB indique le passage de Vérifications à reprendre, puis applique la progression normale du RUN

#### Scenario: Erreur du worker

- **WHEN** le worker s’arrête avec une erreur non résolue
- **THEN** CAB journalise la phase et le code d’erreur disponible, y compris le SQLSTATE lorsqu’il est connu

### Requirement: Retour après réconciliation du bail de Publication

Après réconciliation sur preuves d’un bail de Publication, CAB MUST permettre
le retour au passage nécessaire du même RUN. Le journal de publication MUST
être requalifié à partir de la tête courante et les reçus antérieurs conservés.

#### Scenario: Retour après livraison sans effet

- **WHEN** le bail est expiré, le reçu de livraison établit l’absence d’effet et les preuves Git et du journal sont compatibles
- **THEN** CAB MUST permettre le retour au Nettoyage pour requalifier le passage Publication sans recommencer le RUN.

### Requirement: Accueil et retrait d’une archive dans le même RUN

Pour chaque lot approuvé, FCM et FCMP MUST suivre un seul RUN d’accueil et de
retrait. Les identifiants du change et du RUN MUST dériver du périmètre et du
résultat attendu des tâches, sans préfixe imposé par le prompt ou le projet.

#### Scenario: Accueil qualifié puis retrait

- **WHEN** l’archive d’accueil a passé la qualification de l’étape 9 du RUN et que le retrait exact a été approuvé
- **THEN** CAB MUST autoriser le contrôle du retrait à l’étape 10 du même RUN
- **AND** CAB MUST publier le remplacement et le retrait à l’étape 11 avec les reçus correspondants.

#### Scenario: Reprise de publication

- **WHEN** le retrait est vérifié et que la publication est interrompue
- **THEN** CAB MUST conserver et relire le reçu du retrait dans le même RUN.

### Requirement: Publication GIT d’un retrait préparé dans le worktree

Sous GIT, CAB MUST retirer les archives intégralement couvertes et approuvées
du worktree du RUN au Nettoyage. La publication du même RUN MUST inclure
les suppressions exactes attestées, sans intégrer d’index étranger.

#### Scenario: Effet dans le worktree puis vérification des forges

- **WHEN** la couverture intégrale et l’aperçu restent valides
- **THEN** CAB MUST enregistrer le retrait isolé avant la publication
- **AND** CAB MUST réconcilier la copie principale après vérification de la publication.

### Requirement: Projection protégée des transferts Git publiés

CAB MUST vérifier les chemins du delta publié avant de les reporter.
Le report MUST utiliser un index de projection temporaire compatible avec
les préimages observées et préserver l’index partagé et les fichiers étrangers.

#### Scenario: Reprise avec des fichiers déjà appliqués

- **WHEN** les chemins du delta correspondent à la base ou au contenu publié
- **THEN** CAB MUST appliquer le reste du delta et vérifier le résultat.

#### Scenario: Divergence locale

- **WHEN** un chemin du delta contient une modification locale incompatible
- **THEN** CAB MUST conserver la protection et signaler le chemin concerné.

#### Scenario: Application bornée à la livraison

- **WHEN** seuls certains chemins du projet appartiennent à la livraison GIT ou CICD
- **THEN** CAB MUST appliquer chaque ajout, modification ou suppression admissible dans la copie principale sans modifier l’index commun, les changements extra-RUN ni les rapports gérés par CAB
- **AND** le reçu MUST distinguer les chemins déjà concordants, appliqués et en conflit

#### Scenario: Validation de Publication après report

- **WHEN** CAB vérifie le passage de Publication d’un RUN GIT ou CICD qui dispose d’un commit attesté
- **THEN** il MUST vérifier la restitution des chemins source attribués au RUN avant d’autoriser la Clôture
- **AND** une tête publiée ultérieure peut être utilisée uniquement sur preuve de concordance des entrées concernées

### Requirement: Exécution concurrente des livraisons d’un projet

CAB MUST permettre plusieurs livraisons CICDF d’un même projet à partir de candidats qualifiés et d’artefacts isolés. CAB MUST protéger toute écriture partagée de la livraison et de la Fabrique par une réservation durable identifiant la ressource et l’intention. L’état indéterminé MUST préserver les reçus et les réservations des effets exposés jusqu’à réconciliation sur preuves.

#### Scenario: Travaux et attente ciblée
- **WHEN** deux livraisons du même projet disposent de candidats qualifiés
- **THEN** leurs constructions isolées peuvent avancer simultanément
- **AND** CAB suspend une écriture en conflit en indiquant la ressource et le reçu bloqueur.

#### Scenario: Réponse perdue sur un effet externe
- **WHEN** le résultat d’une écriture partagée est indéterminé après dispatch
- **THEN** CAB conserve la protection au redémarrage et n’autorise la reprise que sur preuve et selon les préconditions du reçu.

#### Scenario: Reçu antérieur à la migration
- **WHEN** les informations d’un reçu historique ne permettent pas de borner un effet encore protégé
- **THEN** CAB maintient une protection conservatoire par projet jusqu’à réconciliation.

### Requirement: Promotion ordonnée des artefacts

CAB MUST lier chaque artefact à la version et à la révision qualifiée de la livraison. CAB MUST sérialiser la promotion des pointeurs et la rétention par dépôt d’artefacts, y compris pour la Fabrique.

#### Scenario: Une ancienne construction s’achève tardivement
- **WHEN** une version plus récente a déjà été promue
- **THEN** CAB préserve les preuves de l’ancienne construction et maintient le pointeur sur la version promue.

### Requirement: Attribution des réponses contenant plusieurs appels CAB

CAB MUST attribuer un relevé natif entier à un seul passage et un seul rôle lorsqu’une preuve unique existe. Lorsque les appels corrélés désignent plusieurs passages, la borne de réponse MAY départager les fenêtres corrélées si une seule contient cette borne.

#### Scenario: Appels visant deux passages successifs

- **WHEN** le relevé est corrélé à deux passages et que l’heure de la réponse appartient à une seule des fenêtres
- **THEN** CAB rattache la mesure une seule fois à ce passage, y compris si le compteur arrive plus tard.

#### Scenario: Corrélation ambiguë

- **WHEN** le passage unique ne peut pas être démontré
- **THEN** CAB signale l’indétermination et conserve les compteurs déjà attribués.

### Requirement: Réconciliation de la couverture tarifaire à la clôture du passage

CAB MUST recalculer la couverture tarifaire sur les bornes clôturées du passage et conserver le coût inconnu si une portion nécessaire ne peut pas être démontrée. La projection MUST conserver la distinction entre montant inconnu et zéro observé.

#### Scenario: Segment déjà ouvert au moment de la clôture

- **WHEN** le dernier segment a été observé pour le passage encore ouvert et que la borne finale du passage devient connue
- **THEN** CAB calcule les coûts justifiables sur la couverture clôturée et propage le résultat au passage, au cycle et au total de session.

#### Scenario: Projection historique répétée

- **WHEN** CAB projette à nouveau les mêmes preuves natives et tarifaires
- **THEN** les mesures attribuées et les totaux persistés restent identiques.

### Requirement: Validation des étapes dispensées

CAB MUST créditer un passage dispensé uniquement lorsque la décision native finale de non-applicabilité et la validation attestent la même tentative. CAB MUST préserver l’état sans exécution du passage et l’exclure des mesures d’exécution.

#### Scenario: Publication non demandée

- **GIVEN** un RUN sans mandat de livraison dont les onze autres étapes sont validées
- **WHEN** CAB constate que la publication est non requise et que le passage est validé
- **THEN** le compteur est 12/12 et le détail indique que la publication non demandée est validée
- **AND** CAB ne déclenche aucun effet de publication et exclut le passage des mesures d’exécution.

#### Scenario: Publication dispensée après le Changelog

- **GIVEN** une tentative de Publication ouverte en attente du Changelog local
- **WHEN** CAB consigne la dispense finale de publication et valide la même tentative
- **THEN** le passage compte une fois, y compris au recalcul historique.

#### Scenario: Décision sans validation correspondante

- **WHEN** seule la dispense ou une validation d’une autre tentative est attestée
- **THEN** le passage ne contribue pas au compteur.

### Requirement: Dispenses propres au profil du RUN

CAB MUST ouvrir et valider chaque passage que le profil enregistré dispense explicitement. Les deux reçus MUST désigner la même tentative et citer le motif. CAB MUST préserver l’absence d’exécution et MUST exiger les attestations normales pour les autres étapes.

#### Scenario: Revalidation d’une archive

- **GIVEN** le profil de revalidation RCAM ou RCAMP à cinq étapes requises
- **WHEN** le RUN avance entre deux étapes requises
- **THEN** CAB ouvre et valide chaque dispense intermédiaire avant d’ouvrir l’étape requise suivante

#### Scenario: Parcours requis incomplet

- **WHEN** une étape requise reste en attente, en échec ou d’issue incertaine
- **THEN** les dispenses ne créditent pas cette étape et l’archivage final reste protégé

### Requirement: Reprise après interblocage sur un commit attesté

CAB MUST vérifier le commit, le tag, la version, les références distantes et l’absence d’étape aval émise avant d’autoriser la reprise d’une livraison concurrente interrompue par 40P01. La continuation MUST préserver le RUN, le reçu, le commit et les étapes achevées.

#### Scenario: Interruption avant le premier effet aval

- **GIVEN** une livraison UNKNOWN dont le commit et l’alignement de version sont attestés
- **WHEN** CAB vérifie le reçu d’interruption 40P01, l’absence de dispatch aval et la concordance des références
- **THEN** la reprise autorisée poursuit les étapes aval avec le commit d’origine sans recréer de livraison.

#### Scenario: Effet aval non écarté

- **WHEN** une étape aval a été ouverte ou une référence diverge
- **THEN** CAB refuse la continuation et conserve le reçu incertain.

#### Scenario: Paquet et forges déjà vérifiés avant retrait de l’index

- **WHEN** le même reçu de livraison atteste le commit, le tag et toutes les étapes amont, et que le retrait de l’index n’a pas été émis
- **THEN** CAB MUST proposer et reprendre le seul retrait natif après vérification des préimages et des réservations
- **AND** CAB MUST conserver les preuves amont et attester la fin sur le même reçu sans rejouer le commit, les publications ou les constructions

#### Scenario: Retrait déjà attesté ou indéterminé

- **WHEN** le retrait est déjà attesté mais que la livraison attend sa preuve finale
- **THEN** CAB MUST reprendre uniquement l’attestation sur des preuves concordantes
- **AND** un retrait ou un effet aval indéterminé MUST rester protégé jusqu’à sa réconciliation

#### Scenario: Retrait d’une préimage importée avant l’envoi versionné

- **GIVEN** un reçu partiel avec commit, tag et alignement de version attestés et aucune étape aval émise
- **WHEN** le retrait est retenu sur une préimage importée qui correspond au parent d’une livraison précédente attestée, et que les références attendues concordent
- **THEN** CAB MUST reprendre le même reçu après vérification des octets, des modes et du périmètre du retrait
- **AND** CAB MUST conserver le commit, le tag, la version et les preuves terminales, et refuser toute mutation locale étrangère

### Requirement: Réconciliation de l’index privé après clôture

CAB MUST permettre un aperçu de réconciliation pour l’index Git privé
ouvert d’un RUN clos. L’aperçu MUST vérifier le reçu terminal, l’identité
et la référence de l’index, l’absence d’effets indéterminés et de réservations,
ainsi que la provenance de chaque écriture indexée ou restante.

#### Scenario: Écritures locales et publiées rapprochées

- **WHEN** les écritures sont préservées à l’identique dans la copie locale ou vérifiées dans une livraison du même projet et que l’instantané privé concorde
- **THEN** CAB MUST distinguer ces preuves dans l’aperçu et n’autoriser que le passage de l’index ciblé à RELEASED
- **AND** CAB MUST préserver l’index commun, l’instantané privé, les références et le reçu de clôture
- **AND** le RUN MAY être archivé après une nouvelle évaluation de son archivabilité

#### Scenario: Chemin archivé ou journal local avancé

- **WHEN** une écriture a été déplacée dans l’archive du change ou que son journal local contient une nouvelle livraison attestée
- **THEN** CAB MUST vérifier les octets déplacés ou reconstruire et vérifier le brouillon indexé avant la restitution

#### Scenario: Preuve devenue divergente

- **WHEN** le contenu, la référence, une réservation ou un effet diverge de l’aperçu
- **THEN** CAB MUST conserver l’index et refuser la restitution

#### Scenario: Demande native sur le RUN clos

- **WHEN** la session native propriétaire applique l’aperçu de libération de l’index privé de son RUN clos
- **THEN** CAB MUST vérifier le connecteur rattaché, le RUN et la source native avant d’atteindre la procédure de réconciliation
- **AND** les autres opérations MUST conserver les protections de leur état de RUN
- **AND** un connecteur étranger ou une source native divergente MUST être refusé

#### Scenario: Rapprochement de l’archive locale

- **WHEN** un change est archivé OpenSpec avec un index privé et des écritures attestées dans le RUN
- **THEN** CAB MUST rapprocher les chemins et leurs empreintes quelle que soit la politique de livraison
- **AND** CAB MUST tenir compte de la politique Git de comparaison des modes et conserver le mode POSIX observé dans la preuve locale
- **AND** CAB MUST conserver ses protections si des octets ou un mode significatif divergent

#### Scenario: Livraison cumulée qui préserve les écritures indexées

- **WHEN** une livraison vérifiée du même projet a enrichi un fichier de l’index privé et que la copie locale correspond à la révision livrée
- **THEN** CAB MUST vérifier que la fusion de la base, des octets indexés et de la livraison reproduit exactement le résultat publié
- **AND** pour le journal de version, CAB MUST vérifier l’entrée du change et son historique indexé à partir de la base privée
- **AND** CAB MUST refuser toute modification locale, tout conflit ou toute preuve de livraison insuffisante

#### Scenario: Horodatage du brouillon remplacé lors de la publication

- **WHEN** la seule différence entre l’entrée ajoutée à l’index privé et celle publiée pour le même change est son horodatage
- **THEN** CAB MUST vérifier le texte et l’historique du brouillon, la preuve de l’Action Changelog et les reçus de forge du commit attesté
- **AND** CAB MUST accepter une avance de l’historique publié qui préserve cette preuve, avec toutes les protections de restitution de l’index

#### Scenario: Clôture après avance publiée du journal

- **WHEN** la projection d’une livraison a été attestée et qu’une livraison ultérieure vérifiée a avancé la même branche
- **THEN** CAB MUST pouvoir restituer le passage de publication et clore le RUN si le journal courant conserve l’historique attesté du reçu
- **AND** CAB MUST préserver la copie de travail et refuser une projection initiale incomplète ou une avance insuffisamment prouvée

#### Scenario: Terminer automatiquement une clôture locale

- **WHEN** la clôture locale attend la fin d’une synchronisation statistique
- **THEN** CAB MUST conserver le même RUN et la même demande de rapport et donner la priorité à leur reprise sur une nouvelle synchronisation automatique, sans retirer le verrou détenu
- **AND** après le scellement CAB MUST tenter la restitution par la vérification d’index existante, sans commit ni publication

#### Scenario: Reprendre une restitution après interruption ou concurrence

- **WHEN** CAB redémarre après le scellement ou reçoit plusieurs demandes concurrentes de clôture du même RUN
- **THEN** CAB MUST conserver un seul reçu de clôture et reprendre la restitution sur les preuves locales disponibles
- **AND** CAB MUST conserver l’index et le motif de blocage si une preuve est divergente ou si un effet reste indéterminé

#### Scenario: Avance locale attestée du journal

- **WHEN** des actions Changelog de RUNs clôturés sans livraison ont ajouté des entrées au journal local après la capture de l’index
- **THEN** CAB MUST vérifier une chaîne non ambiguë d’empreintes des entrées et de leurs reçus jusqu’au journal courant
- **AND** CAB MUST conserver les deux index, le journal, leurs références et les reçus de clôture
- **AND** CAB MUST refuser l’application si l’aperçu est devenu périmé ou si une divergence ou un effet indéterminé subsiste.

### Requirement: Reprise d’une publication Git sans tag sur commit attesté

CAB MUST proposer un aperçu d’une livraison Git sous NV interrompue après son commit, y compris si certaines forges ont déjà confirmé l’envoi. Il MUST vérifier le commit, l’index, le reçu d’interruption ou la preuve de projection locale retenue, les dispenses de version ainsi que les branches et tags des forges sur le plan d’origine.

#### Scenario: Effet aval vierge sur un reçu interrompu

- **GIVEN** un commit attesté et un worker interrompu avant le premier effet distant
- **WHEN** une autorisation de reprise concorde avec l’aperçu courant
- **THEN** CAB MUST continuer sur le même RUN, le même reçu et le même commit, avec la version et les tags conservés.

#### Scenario: Divergence ou effet aval indéterminé

- **WHEN** une empreinte, une référence ou une preuve de dispense diverge, ou qu’un effet aval est indéterminé
- **THEN** CAB MUST refuser l’admission et conserver le reçu à réconcilier.

#### Scenario: Projection locale retenue avant les envois

- **GIVEN** un commit attesté et une projection locale retenue sur des réservations étrangères, avec un reçu et une preuve de nettoyage concordants
- **WHEN** les chemins redeviennent disponibles et les références locales et distantes concordent avec l’aperçu
- **THEN** CAB MUST conserver la preuve initiale et reprendre la projection, puis les envois sur le même RUN, le même reçu et le même commit
- **AND** CAB MUST revérifier les réservations et refuser toute divergence de chemin, de référence ou d’effet aval avant de poursuivre

#### Scenario: Préimages locales importées avant le commit

- **GIVEN** la projection locale est retenue sur des fichiers importés au début du worktree privé et le commit correspondant est attesté
- **WHEN** les préimages, la fusion, les références et les réservations concordent avec l’aperçu sous verrou
- **THEN** CAB MUST vérifier que la fusion avec les préimages produit exactement les objets du commit ou, si un chevauchement empêche la fusion textuelle, que l’import initial, la capture avant édition, l’index qualifié et le fichier final du worktree attestent ces mêmes objets
- **AND** CAB MUST sauvegarder les contenus locaux avant de projeter les fichiers
- **AND** CAB MUST reprendre le même reçu depuis le commit attesté en conservant la version, les tags et les preuves de forge
- **AND** une divergence de contenu, une réservation étrangère ou un effet aval indéterminé MUST maintenir la protection du reçu.

#### Scenario: Retrait du worktree après intégration de rapports attestés

- **GIVEN** une projection synchronisée et un reçu partiel retenu avant tout envoi par le retrait du worktree
- **WHEN** les seuls écarts correspondent aux préimages des rapports attestés dans le plan de commit et aux objets enregistrés dans le commit
- **THEN** CAB MUST pouvoir terminer le retrait et poursuivre le même reçu après revérification des preuves et des forges
- **AND** CAB MUST préserver le worktree et refuser le retrait si un octet étranger à ces rapports diverge
- **AND** CAB MUST conserver les observations terminales et rattacher les effets restants à un nouveau passage corrélé au même reçu

#### Scenario: Une partie des forges a confirmé l’envoi

- **GIVEN** le commit est attesté et les seules étapes d’envoi déjà exécutées disposent de reçus terminaux vérifiés
- **WHEN** le worker est interrompu et les branches et tags concordent avec l’état attendu pour chaque forge
- **THEN** CAB MUST continuer depuis le même reçu et envoyer le commit uniquement aux forges dont l’envoi reste à effectuer
- **AND** CAB MUST préserver les reçus d’envoi et de vérification déjà acquis et conserver la version et les tags.

#### Scenario: Deadlock pendant une écriture du suivi de publication

- **WHEN** PostgreSQL interrompt une transaction locale de suivi d’une étape de forge
- **THEN** CAB MUST reprendre de façon bornée cette écriture ou cette projection et MUST NOT redispatcher l’envoi ou le commit.

### Requirement: Inventaire statistique indépendant des métadonnées de session

Lors de l’inventaire statistique, CAB MUST sélectionner explicitement le chemin source, les compteurs et l’empreinte des tâches qu’il persiste sur le change. Les métadonnées destinées aux sessions MUST rester utilisables par leur projection.

#### Scenario: Inventaire de changes avec et sans lot attesté

- **WHEN** l’inventaire lit les observations de changes avec et sans code de lot
- **THEN** CAB conserve les compteurs et l’empreinte des tâches de chaque change
- **AND** la génération du rapport du change et du rapport du projet se termine
- **AND** le code de lot attesté reste disponible dans la projection Electric des sessions.

#### Scenario: Métadonnée d’observation future

- **WHEN** l’observation apporte un champ propre aux sessions en plus des données de tâches
- **THEN** le rapport statistique peut être généré avec les seuls champs attendus.

### Requirement: Reprise de la Publication après rattachement au premier commit

CAB MUST préserver l’identité du RUN et sa version cible lorsqu’il réconcilie un index sans base après un refus du prévol de Publication.

#### Scenario: Nouvelle tentative après un refus sans livraison

- **WHEN** le reçu de Publication est terminé en échec avant création de livraison, le rapprochement de l’index est attesté et les références distantes attendues concordent
- **THEN** CAB MUST permettre une nouvelle tentative à l’étape 11 pour le même RUN, la même version et le même périmètre de publication
- **AND** CAB MUST conserver le reçu du refus initial, le changelog soumis et les attestations qui couvrent encore le candidat

#### Scenario: Qualification affectée

- **WHEN** le candidat issu du rapprochement ne correspond plus aux preuves de qualification
- **THEN** CAB MUST demander les contrôles affectés avant d’autoriser la Publication

### Requirement: Reprise CICDF après une préparation de version manquante

CAB MUST vérifier au prévol la préparation exigée par le plan de livraison et revérifier sa validité dans le worker.

#### Scenario: Préparation manquante à l’admission

- **WHEN** la livraison requiert une préparation de la version cible et que son reçu manque
- **THEN** CAB MUST refuser l’admission avant création d’une livraison

#### Scenario: Échec certain de la version avant tout effet

- **WHEN** un reçu CICDF a échoué au contrôle de la préparation, que les étapes suivantes sont vierges et que la préparation correspond désormais à la cible
- **THEN** CAB MUST présenter en lecture seule les preuves du reçu, du premier effet absent, du HEAD, de l’index, de la version, des références distantes et de la qualification
- **AND** CAB MUST revérifier ces preuves sous verrou à partir de l’empreinte et autoriser la reprise sur le même reçu en conservant l’échec original
- **AND** une répétition du même identifiant MUST restituer le reçu de l’application déjà effectuée

#### Scenario: Préparation tardive modifiant les sources

- **WHEN** la préparation modifie la révision qualifiée ou les chemins de version
- **THEN** CAB MUST demander la requalification avant d’admettre la reprise de la publication
- **AND** CAB MUST refuser la reprise en présence d’une divergence non attestée ou d’un effet aval.

#### Scenario: Comparer le plan Git historique après préparation tardive

- **WHEN** la préparation tardive ne change ni les fichiers ni la révision qualifiée et que les deux plans utilisent des options historiques distinctes
- **THEN** CAB MUST reproduire séparément l’empreinte à l’admission et celle du plan du reçu avec les règles du profil enregistré
- **AND** CAB MUST conserver ses contrôles de références, d’index, de qualification et d’absence d’effet avant de réadmettre le même reçu
- **AND** l’admission et le worker MUST appliquer les mêmes options pour les nouvelles livraisons.

#### Scenario: Rafraîchissement du cache de stat de l’index privé

- **WHEN** la reprise après préparation tardive intacte observe l’empreinte privée exacte du plan du reçu, mais une empreinte brute historique différente à l’admission
- **THEN** CAB MUST vérifier que l’index courant correspond à la référence de conservation et reproduire intégralement les plans du reçu et de l’admission en réutilisant l’empreinte brute historique pour ce seul calcul
- **AND** CAB MUST conserver l’empreinte brute observée dans la preuve et refuser un écart de l’index partagé, des entrées, de la référence de conservation, de la qualification, des paramètres ou des références de publication
- **AND** les vérifications de lecture du changelog MUST éviter un rafraîchissement implicite de l’index privé.

#### Scenario: Réouverture après réconciliation sans effet et changelog attesté

- **WHEN** la réconciliation sans effet du reçu prescrit la réouverture de la publication et que le changelog de la tentative réconciliée est attesté
- **THEN** CAB MUST reprendre le même reçu avec son changelog qualifié si la version, le plan, la qualification, l’index, le journal et les références concordent
- **AND** CAB MUST conserver la preuve du changelog sans demander une réservation d’écriture
- **AND** une divergence MUST produire un refus explicite avant tout nouvel effet.

#### Scenario: Provenance d’une archive sans RUN créateur de l’index

- **WHEN** CAB envisage d’attribuer un fichier archivé à un index dont le RUN initial a été retiré
- **THEN** CAB MUST refuser l’attribution lorsque la provenance applicable ne peut plus être vérifiée et produire un diagnostic de provenance.

### Requirement: Fusion et retrait d’un worktree avant la livraison

Pour un RUN avec worktree de codage et change archivé, ainsi que pour un nouveau candidat de publication intégrale CICDF ou GITF, CAB MUST fusionner localement le résultat qualifié en Publication après un premier passage au Nettoyage, revenir au Nettoyage puis reprendre la Publication sur le même RUN, le même reçu et le même commit. Le reçu MUST lier la révision, l’archive applicable, l’intégration vérifiée et les effets suivants.

#### Scenario: Fusion attestée et retrait

- **WHEN** la fusion locale est vérifiée et le worktree est éligible au retrait
- **THEN** CAB MUST revenir au Nettoyage, retirer le dossier et son enregistrement Git puis supprimer la branche locale de session ou les références temporaires propres au worktree de publication
- **AND** CAB MUST vérifier l’absence de ces ressources avant de reprendre la Publication depuis le commit attesté sans répéter la fusion.

#### Scenario: Protection d’un worktree

- **WHEN** l’intégration, l’identité, l’occupation ou le contenu local empêchent de prouver un retrait sûr
- **THEN** CAB MUST conserver les éléments protégés et consigner le motif dans le reçu.

#### Scenario: Reprise après interruption

- **WHEN** un passage reprend après un effet partiel ou indéterminé
- **THEN** CAB MUST réconcilier le même reçu et poursuivre uniquement les effets admissibles restant à exécuter.

#### Scenario: Parcours sans worktree

- **WHEN** un RUN hors publication intégrale est dispensé de worktree ou qu’un RUN suit un reçu historique
- **THEN** CAB MUST conserver le parcours de publication admissible dans son profil.

#### Scenario: Nettoyage avant les effets externes d’une publication intégrale

- **WHEN** le premier passage en Publication a attesté la fusion locale du candidat intégral
- **THEN** CAB MUST attendre la vérification du retrait complet de son worktree avant tout envoi Git ou toute fabrication ou publication d’artefact de ce candidat
- **AND** CAB MUST reprendre les effets autorisés depuis le commit attesté sur le même reçu.

#### Scenario: Deadlock pendant le retrait postcommit

- **WHEN** une erreur PostgreSQL transitoire interrompt le retrait d’un worktree après l’intégration attestée
- **THEN** CAB MUST reprendre le seul nettoyage de façon bornée et vérifier les ressources éventuellement déjà retirées.

#### Scenario: Retrait effectué avant la perte du reçu local

- **GIVEN** la projection locale, le commit et l’intention de retrait sont attestés, le worktree et ses références propres sont absents et aucun effet aval n’a été dispatché
- **WHEN** l’interruption est confirmée et les références locales et distantes concordent
- **THEN** CAB MUST réconcilier la preuve de retrait du même reçu et reprendre uniquement les étapes de publication restantes
- **AND** CAB MUST conserver le commit, la version, les tags et les reçus antérieurs
- **AND** toute divergence ou tout effet aval incertain MUST bloquer la reprise.

### Requirement: Réutilisation des résultats par entrées qualifiées

Un contrôle local MAY déclarer ses entrées dans le périmètre du RUN. CAB MUST vérifier ces entrées avant d’enregistrer la preuve et lorsque la preuve est réutilisée. Une recette inchangée dont les entrées concordent MUST rester utilisable après une édition documentaire ou une relocalisation autorisée. Un changement de commande, d’entrée ou de preuve MUST rendre nécessaire une nouvelle qualification.

#### Scenario: Édition sans incidence sur un contrôle
- **WHEN** les sources du RUN évoluent en dehors des entrées déclarées d’un contrôle réussi
- **THEN** CAB conserve le reçu existant sans réexécuter le contrôle

### Requirement: Brouillon de journal attribué à sa tentative

Lors d’une reprise ou d’une avance de branche, CAB MUST pouvoir identifier le brouillon attribué au change et comparer l’historique restant à sa base attestée. CAB MUST préserver l’historique et attendre une seule entrée du change. Une divergence historique MUST rester visible.

#### Scenario: Journal de la base enrichi
- **WHEN** le journal local ne diffère de la base attestée que par un brouillon du même RUN
- **THEN** CAB traite ce brouillon comme l’entrée à valider et non comme une entrée historique

### Requirement: Contrôle commun de projection à la clôture

L’ouverture et le scellement de la clôture MUST utiliser le contrôle commun de projection de la livraison. Une projection divergente ou indisponible MUST conserver son diagnostic et suspendre la clôture.

#### Scenario: Projection synchronisée
- **WHEN** la projection de la livraison satisfait le contrôle commun
- **THEN** l’ouverture et le scellement MUST poursuivre leurs validations normales.

#### Scenario: Projection divergente
- **WHEN** le contrôle commun signale une divergence de projection
- **THEN** l’ouverture et le scellement MUST protéger la clôture et conserver le diagnostic.

### Requirement: Report TED à partir des preuves du consommateur actif

CAB MUST permettre la revue et le report TED sur la preuve technique de la révision active. Les preuves supplémentaires déclarées dans le contrat de livraison MUST être vérifiées selon leur propre étape.

#### Scenario: Consommateur actif vérifié sans navigateur

- **WHEN** le consommateur atteste les empreintes attendues et les contrôles techniques déclarés réussissent
- **THEN** CAB MUST admettre la revue TED sans exiger une exécution navigateur par l’agent.
- **AND** le report MUST vérifier de nouveau la même révision et les préimages des sources.

### Requirement: Reprise versionnée après interruption du verrou de nettoyage

CAB MUST borner le verrou du nettoyage de publication à la ligne de livraison. CAB MUST préserver le commit et les étapes acquises d’un reçu qui peut reprendre après une interruption de ce verrou.

#### Scenario: Relation facultative de la livraison sous PostgreSQL

- **WHEN** la lecture du nettoyage inclut une relation facultative
- **THEN** CAB MUST verrouiller uniquement la ligne de livraison et conserver le comportement du nettoyage pour les périmètres applicables.

#### Scenario: Reprise avant le premier effet distant

- **WHEN** le commit et le retrait local sont attestés et l’interruption au verrou est corrélée au reçu sans étape aval émise
- **THEN** CAB MUST vérifier les preuves locales, la configuration et les références distantes, puis reprendre les étapes restantes sur ce reçu sans recréer le commit ni le tag.
- **AND** CAB MUST rattacher les répétitions d’une même demande à la même admission.

#### Scenario: Preuves divergentes ou effet aval incertain

- **WHEN** une preuve de l’interruption, de la projection ou des références diverge, ou un effet aval ne peut pas être réconcilié
- **THEN** CAB MUST conserver le reçu protégé et expliquer la divergence.

### Requirement: Reprise des écritures expirées avec fusion prouvée du worktree

Avant qualification, CAB MUST pouvoir reprendre la réservation des écritures expirées d’un worktree privé lorsque la branche commune a avancé et que la fusion du contenu écrit est vérifiée.

#### Scenario: Avance compatible sur un chemin commun

- **WHEN** la préimage privée, l’index et les preuves de réservation correspondent et que la branche commune contient une contribution compatible sur le même chemin
- **THEN** CAB MUST lier l’aperçu de fusion au reçu de reprise et revérifier sa concordance avant de réacquérir les réservations du même RUN.
- **AND** CAB MUST conserver les sources et l’index lors de l’aperçu et utiliser le passage normal de qualification pour intégrer et tester le résultat.

#### Scenario: Divergence ou effet non réconcilié

- **WHEN** le contenu, le mode, la branche, l’index, une réservation étrangère ou un effet non réconcilié empêche de prouver cette fusion
- **THEN** CAB MUST garder la reprise protégée et conserver les preuves antérieures.

#### Scenario: Consommer la preuve d’une réconciliation déjà effectuée

- **WHEN** la réconciliation générale du worktree privé est déjà attestée après l’expiration des baux d’écriture du même RUN en attente
- **THEN** CAB MUST lier la reprise au reçu exact de l’avance, conserver les observations historiques et proposer une nouvelle tentative sur le même RUN
- **AND** CAB MUST vérifier que les chemins expirés, leur index partagé et l’identité du worktree concordent avant d’admettre les écritures
- **AND** CAB MUST refuser une avance non attestée, un chemin modifié ou un effet non réconcilié sans refaire la réconciliation.

#### Scenario: Réconciliation générale demandée pendant une reprise de bail

- **WHEN** le worktree doit avancer alors qu’une reprise spécialisée est requise pour des écritures expirées
- **THEN** CAB MUST refuser le parcours général avant de déplacer le worktree ou de modifier son index.

### Requirement: Reprise d’une release Debian GitHub incertaine sur preuve d’absence

CAB MUST conserver l’effet Git et le paquet acquis lors d’une interruption de la seule release Debian GitHub. Il MUST vérifier la provenance et l’état du reçu avant sa continuation.

#### Scenario: Release absente avec tag et paquet attestés

- **WHEN** la lecture authentifiée atteste le tag, l’absence de la release et la concordance du paquet et des effets locaux
- **THEN** CAB MUST pouvoir reprendre la seule release sur le même reçu après vérification de la même preuve au worker.
- **AND** CAB MUST conserver le commit, le build et les releases déjà acquises.

#### Scenario: Release ou asset concurrent

- **WHEN** l’inventaire ou les références divergent de la preuve admise, ou un asset différent apparaît
- **THEN** CAB MUST protéger l’effet initial et préserver l’asset observé.

#### Scenario: Répétition de la même demande

- **WHEN** une demande reçue de nouveau correspond à la même admission durable
- **THEN** CAB MUST restituer cette admission et son reçu.

#### Scenario: Release Debian publiée et nettoyage GitHub indéterminé

- **WHEN** la release GitHub et les paquets sont attestés, et que seul le nettoyage GitHub est indéterminé
- **THEN** CAB MUST relire l’inventaire et lier au reçu d’origine les actifs à conserver et les suppressions encore admissibles selon la politique vérifiée
- **AND** CAB MUST limiter les effets aux assets obsolètes encore présents dont l’identité concorde
- **AND** CAB MUST conserver le commit, le tag, les envois, les builds, les releases et les reçus déjà acquis.

#### Scenario: Vérifier une rétention reprise

- **WHEN** les actifs à conserver sont présents et le nouvel inventaire confirme la rétention attendue
- **THEN** CAB MUST conserver la preuve de réconciliation et poursuivre les seules vérifications en attente de la livraison d’origine
- **AND** CAB MUST protéger l’effet si une observation diverge ou reste indéterminée.

### Requirement: Résolution explicite d’un conflit sur une écriture expirée

CAB MUST accepter une résolution vérifiée pour un chemin expiré en conflit
dans le worktree privé. La preuve MUST couvrir l’objet de résolution, les
préimages, l’index et la branche observée.

#### Scenario: Résolution du chemin expiré

- **WHEN** la résolution est connue, le chemin est dans le périmètre de l’écriture expirée et les préimages concordent
- **THEN** CAB MUST retrouver le même objet Git et recalculer la preuve avant de réacquérir les réservations du même RUN.
- **AND** CAB MUST préserver le contenu et l’index lors de l’aperçu.

#### Scenario: Résolution non admissible

- **WHEN** le contenu est hors périmètre, l’objet Git est absent ou la preuve a divergé
- **THEN** CAB MUST maintenir la protection et préciser la divergence.

### Requirement: Sélection des forges actives pour la publication

CAB MUST limiter les nouveaux accès de publication Git et d’artefacts aux forges actives du projet et préserver les reçus historiques.

#### Scenario: Publication avec une forge désactivée

- **WHEN** CAB prépare une nouvelle publication et une forge distante est à 0
- **THEN** CAB MUST omettre cette forge des cibles sans effectuer de sonde distante sur cette forge.

#### Scenario: Désactivation après préparation

- **WHEN** une forge passe à 0 après la préparation de la publication ou avant la reprise d’une étape distante
- **THEN** CAB MUST empêcher tout nouvel effet et toute vérification distante sur cette forge à 0.
- **AND** les effets déjà émis MUST rester documentés avec leur état et leur reçu d’origine.

### Requirement: Clôture NV après retrait vérifié du worktree

CAB MUST utiliser le reçu Git terminal de la tentative active du même RUN comme preuve de conservation de version à la clôture d’un GIT + NV de périmètre change, lorsque le retrait du worktree est attesté par ce reçu. La version, la révision, le commit, les vérifications par forge et le retrait MUST concorder. L’admission des effets Git conserve les règles NV existantes.

#### Scenario: Version publiée différente de l’attestation initiale

- **WHEN** la Publication a conservé une version courante plus récente que l’attestation de Versionning et que le worktree a été retiré
- **THEN** CAB MUST utiliser la version du reçu terminal et conserver l’attestation initiale
- **AND** CAB MUST reprendre la seule clôture, y compris si une publication successeur scellée couvre l’avance de la branche.

#### Scenario: Reçu incomplet ou divergent

- **WHEN** la preuve du RUN, de sa génération, de la version, d’une forge, des tags ou du retrait est absente, divergente ou incertaine
- **THEN** CAB MUST maintenir la protection et laisser consultables les preuves acquises.

#### Scenario: Nouvelle consultation après interruption

- **WHEN** la même preuve est relue après interruption ou depuis deux demandes concurrentes
- **THEN** CAB MUST obtenir la même décision à preuves constantes sans réémettre d’effet Git.
#### Scenario: Révision de clôture différente du plan du successeur

- **WHEN** la révision du sceau terminal diffère de la révision publiée par un successeur sur la même branche
- **THEN** CAB MUST retrouver dans le sceau la preuve de publication du reçu successeur, vérifiée par son producteur, son RUN, sa génération, sa révision et son empreinte
- **AND** CAB MUST conserver ses vérifications d’ascendance, de branche, de forges et de continuité du changelog.

### Requirement: Conserver ou requalifier une preuve après une livraison achevée

CAB MUST permettre à un contrôle local de déclarer que ses entrées sont comparées par contenu lisible et bits exécutables. Une preuve existante conserve le contrat sous lequel elle a été produite.

#### Scenario: Reporter des fichiers lus par un contrôle de contenu

- **WHEN** le contenu et le caractère exécutable des entrées restent identiques et le propriétaire du projet conserve leur accès en lecture
- **THEN** une variation des autres bits de permission ne périme pas une preuve établie sous ce contrat

#### Scenario: Requalifier après le nettoyage sans republier

- **WHEN** la clôture manque d’une preuve locale périmée après une livraison achevée avec les références et l’artefact vérifiés
- **THEN** CAB vérifie les entrées déclarées contre le commit livré et la source courante
- **AND** CAB autorise la commande de contrôle déclarée dans un atelier isolé, rattache son résultat à ce RUN et nettoie l’atelier avant clôture
- **AND** CAB préserve les preuves antérieures, refuse une source divergente ou un effet non réconcilié et conserve la livraison, le commit et le tag existants

### Requirement: Reprise persistante du retrait différé d'un worktree de session

CAB MUST inscrire le retrait différé dans le reçu d'origine avec le commit intégré, la cible et l'identité de la copie. La réussite de la publication MUST conserver le résultat de retrait comme différé tant que le retrait reste à effectuer. Le retrait MUST utiliser le même contrôle Git en publication, en clôture et après redémarrage.

#### Scenario: Réservation étrangère libérée

- **GIVEN** une publication attestée et une projection dont les seuls obstacles sont des réservations étrangères
- **WHEN** la projection redevient sûre
- **THEN** CAB MUST reprendre la projection sur le même reçu sous verrou, puis réévaluer le retrait à la clôture
- **AND** CAB MUST conserver le commit et les effets de publication acquis.

#### Scenario: Préimages de rapports attestées

- **GIVEN** le RUN clôturé, sa projection attestée et une copie de session intégrée conservée par un reçu de retrait différé
- **WHEN** les écarts locaux correspondent aux préimages et rapports attestés par ce reçu
- **THEN** CAB MUST employer les preuves de publication pour réconcilier la copie avant le retrait
- **AND** CAB MUST conserver la copie et le motif si un contenu local ne correspond pas à ces preuves.

#### Scenario: Interruption après retrait du worktree

- **GIVEN** une intention persistante et une interruption entre le retrait du worktree et celui de sa branche
- **WHEN** CAB reprend le traitement sous verrou
- **THEN** CAB MUST vérifier l'intégration et l'identité de la référence restante avant de la retirer
- **AND** CAB MUST confirmer l'absence de la référence locale, du rattachement Git et du dossier avant d'attester le retrait
- **AND** CAB MUST préserver les reçus de publication et laisser les copies protégées ou sans intention admissible à leur état observé.

#### Scenario: Retrait encore en attente lors de l’archivage définitif

- **GIVEN** la clôture du RUN et l’archive OpenSpec préparée pour un change terminé
- **WHEN** la copie privée existe sur disque, reste inscrite dans Git ou conserve sa branche de session et aucune conservation explicite n'est admissible
- **THEN** CAB MUST bloquer l’archivage définitif de la session et afficher le retrait restant
- **AND** CAB MUST conserver la publication, la copie locale et les reçus existants
- **AND** CAB MUST reprendre l’archivage et l’activation automatique admissibles après retrait vérifié, sur le même RUN et paquet

#### Scenario: Session d’un change volontairement laissé ouvert

- **WHEN** le change est effectivement encore ouvert et la session est archivable selon le parcours de blocage
- **THEN** CAB MUST laisser le worktree en place et permettre l’archivage de cette session sous les garde-fous du blocage.

#### Scenario: Retrait guidé d’une copie sans propriétaire couvert par un successeur

- **GIVEN** une copie privée CAB intégrée, sans RUN propriétaire et sans autre change actif dans la copie
- **WHEN** l’administrateur désigne le change terminé et le RUN successeur qui l’a livré
- **THEN** CAB MUST vérifier le sceau, la livraison et les forges du successeur, l’intégration du commit et la couverture exacte de chaque bloc du delta OpenSpec du change
- **AND** CAB MUST reconstruire une copie de contrôle à partir d’une sauvegarde du contenu local et de l’index avant le retrait
- **AND** CAB MUST conserver la sauvegarde restaurable et les preuves dans le reçu.

#### Scenario: Preuve de remplacement ou sauvegarde insuffisante

- **WHEN** l’identité, la présence d’un propriétaire, le change ouvert, le reçu successeur, la sauvegarde ou le contenu observé diverge
- **THEN** CAB MUST refuser l’effet restant et préserver la copie et les reçus
- **AND** une reprise MUST retrouver le même reçu et vérifier les preuves avant chaque retrait restant.

#### Scenario: Archivage avec conservation explicite

- **WHEN** la session est clôturée, la livraison et la conservation du worktree sont attestées et le demandeur choisit la conservation sur un aperçu valide
- **THEN** CAB MUST archiver en conservant le dossier, son rattachement et sa branche
- **AND** si une activation post-clôture est requise et déjà attestée, CAB MUST rattacher le reçu existant dans la même transaction que l’archivage
- **AND** CAB MUST retrouver le même reçu à demande identique et refuser un aperçu périmé ou un effet non réconcilié

### Requirement: Reprise de qualification après rétablissement de l’accès au worktree

CAB MUST permettre la reprise du même RUN avant publication lorsque la réconciliation de son worktree a empêché la lecture d’une source par l’atelier et que l’accès est rétabli. CAB MUST lier la reprise aux reçus, à la révision actuelle, à l’identité du worktree et au passage d’origine.

#### Scenario: Reprendre une qualification en échec ou clôturée bloquée

- **WHEN** les reçus d’un passage de Vérifications prouvent un refus de lecture attribuable à l’avance du worktree
- **AND** la source, la révision et les accès sont vérifiés et aucun effet incertain ou concurrent n’empêche la reprise
- **THEN** CAB conserve les reçus de qualification et de blocage et ouvre une nouvelle tentative de Vérifications sur le même RUN
- **AND** la même demande retrouve son reçu sans créer de seconde tentative

#### Scenario: Protéger un RUN à la frontière de publication

- **WHEN** le worktree ou les reçus divergent, un accès reste indisponible ou un effet demeure indécis
- **THEN** CAB refuse la reprise et expose la condition empêchante

### Requirement: Reprise administrative d’un RUN clos après restauration TED

CAB MUST permettre au seul administrateur local de rouvrir le RUN direct d’origine avant publication, après une recette TED échouée, une restauration Web confirmée et une clôture bloquée attestée.

#### Scenario: Rouvrir la même identité après contrôle des preuves

- **WHEN** l’administrateur confirme l’empreinte d’un aperçu encore valide et l’autorisation du développeur
- **THEN** CAB MUST vérifier le reçu de restauration, les documents de clôture, le worktree, la recette échouée, les réservations et l’absence de publication concurrente ou engagée
- **AND** CAB MUST remettre le même RUN en état de travail, conserver son SID, son worktree et le reçu initial et exiger une nouvelle tentative d’implémentation
- **AND** le même identifiant de demande MUST restituer le même résultat

#### Scenario: Préserver les frontières d’un RUN protégé

- **WHEN** la clôture ou la restauration diverge, une livraison a été engagée, une source est gelée ou un effet demeure indécis
- **THEN** CAB MUST refuser l’opération sans modifier le RUN ni rejouer de restauration

### Requirement: Réouverture administrative d’un RUN bloqué à Vérifications avant publication

CAB MUST permettre à l’administrateur local de rétablir un RUN direct à son passage de Vérifications après une clôture bloquée attestée avant publication. CAB MUST lier cette action à la validation du développeur et à l’empreinte d’un aperçu des preuves.

#### Scenario: Rétablir le même RUN avec ses reçus

- **WHEN** la clôture bloquée, le change actif et les contrôles terminaux dont un échec sont tous attestés
- **AND** les preuves et la révision de l’aperçu concordent et aucun effet ou RUN concurrent ne protège la reprise
- **THEN** CAB rétablit le même RUN à Vérifications avec son SID, ses mandats et ses reçus
- **AND** CAB ne lance aucune tentative ni vérification et conserve le reçu initial de clôture dans l’audit
- **AND** la même demande retrouve son reçu

#### Scenario: Refuser une reprise protégée

- **WHEN** la demande présente une empreinte périmée, une publication, un effet incertain ou une identité divergente
- **THEN** CAB refuse la transition et conserve l’état observé

### Requirement: Clôture d’un RUN de développement sur preuve d’une reprise livrée

CAB MUST permettre à l’administrateur local de préparer la clôture d’un RUN de développement bloqué dont la reprise du même change est liée, livrée et clôturée dans la même session. CAB MUST conserver le contrat de développement et le reçu de blocage.

#### Scenario: Clore sur une preuve de reprise admissible

- **WHEN** la reprise couvre les chemins et les critères initiaux, le change est archivé et aucun effet ni réservation ne protège le RUN initial
- **THEN** CAB permet d’ouvrir et de valider chaque passage manquant dans l’ordre
- **AND** CAB enregistre un reçu CLOSED après la dernière validation, en citant la clôture de la reprise, sa livraison et le reçu de blocage initial
- **AND** CAB ne rejoue aucune opération, livraison ni activation

#### Scenario: Refuser une preuve divergente

- **WHEN** le périmètre, l’identité, la qualification, le reçu ou l’état des effets diverge de l’aperçu
- **THEN** CAB refuse la transition et conserve le dernier état attesté

#### Scenario: Reprendre une demande après réponse perdue

- **WHEN** la même demande autorisée est présentée de nouveau avec le même identifiant
- **THEN** CAB restitue le même reçu et refuse toute autre intention sous cet identifiant

#### Scenario: Régulariser une clôture déjà enregistrée

- **WHEN** une clôture sur reprise livrée a été enregistrée alors que des passages du RUN initial restent à valider
- **THEN** CAB conserve les reçus de blocage et de clôture existants, et enregistre une validation distincte pour chaque passage restant

### Requirement: Validation intégrale avant archivage final d’une session CAB

La clôture et l’archivage final d’une session CAB régie par un cycle de douze étapes MUST exiger une ouverture et une validation attestées pour chacune des douze étapes. Le mandat CAB MUST imposer cette obligation à tous les parcours de ce cycle.

#### Scenario: Valider un passage sans action

- **WHEN** le profil ou la reprise dispense une étape d’effet
- **THEN** CAB effectue le contrôle, enregistre son ouverture et sa validation sur la même tentative, puis indique le motif de dispense sur le passage terminé

#### Scenario: Protéger l’archivage final

- **WHEN** une étape ne dispose pas d’une validation sur sa tentative courante
- **THEN** CAB refuse la clôture ou le nouvel archivage final et indique les étapes manquantes
- **AND** l’archivage OpenSpec reste exécuté à l’étape 9 selon ses propres critères

### Requirement: Présentation d’un passage effectué sans effet

CAB MUST distinguer un passage effectué et validé sans effet d’un passage non effectué. Le détail MUST exposer la provenance de la validation, ainsi que les mesures de tokens attestées ou leur absence.

#### Scenario: Valider une reprise sans effet

- **WHEN** CAB vérifie une étape sur la preuve d’une reprise livrée
- **THEN** CAB affiche le passage terminé avec le reçu réutilisé
- **AND** CAB ne crée aucun compteur de tokens sans preuve native

#### Scenario: Corriger un passage historique validé

- **WHEN** les reçus concordants prouvent qu’un passage historique signalé comme non exécuté a été ouvert et validé
- **THEN** CAB corrige son état sur preuve, en conservant ses horodatages, les reçus et l’ancien état dans l’audit

### Requirement: Projection du cycle d’une sonde complétée sur preuves

CAB SHALL comptabiliser les étapes couvertes par un reçu de complétion administratif de sonde TED en distinguant les étapes attestées et les dispenses du profil.

#### Scenario: Cycle dûment complété

- **GIVEN** un reçu de complétion conservé dans le journal du même RUN
- **WHEN** CAB projette ou reconstruit sa progression
- **THEN** la progression indique le cycle complet et distingue la preuve du prévol, la vérification administrative, la clôture et les dispenses justifiées
- **AND** ces dispositions ne fabriquent ni tentative, ni temps d’exécution, ni validation d’une livraison

### Requirement: Archivage d’une session de sonde sur dossier documentaire vérifié

CAB SHALL rendre une session de sonde clôturée archivable après vérification des tâches OpenSpec et du reçu documentaire rattachés au même RUN.

#### Scenario: Archivage admissible

- **GIVEN** le RUN possède un reçu documentaire concordant avec une archive OpenSpec complète
- **WHEN** CAB évalue puis applique l’archivage de la session sur le même reçu
- **THEN** CAB conserve le RUN, le SID, la clôture et les événements de la sonde, et expose un reçu d’archivage

#### Scenario: Dossier absent ou divergent

- **WHEN** le dossier ou la preuve de ses tâches manque ou diverge
- **THEN** CAB garde l’archivage protégé même si le cycle de la sonde est complété

### Requirement: Report individuel d’une contribution TED Web partagée

CAB MUST lier le report au RUN, à sa contribution exacte, à ses contrôles actifs, à sa revue et à la génération commune correspondante. Le report MUST utiliser les réservations et préimages source du RUN. Il MUST vérifier la génération active avant écriture et conserver la référence au reçu commun.

#### Scenario: Reporter deux contributions qualifiées

- **WHEN** les recettes individuelles et les revues acceptent la même génération commune
- **THEN** CAB MUST reporter dans chaque RUN uniquement les fichiers autorisés de sa contribution
- **AND** chaque RUN MUST pouvoir suivre son propre cycle de publication

#### Scenario: Une preuve ne correspond plus au report

- **WHEN** la preuve provient d’une copie privée, d’un autre RUN, ou d’une génération qui a changé depuis la revue
- **THEN** CAB MUST refuser le report et conserver la preuve avec son identité d’origine
