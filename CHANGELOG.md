# Historique des versions

## 3.89.0 - 2026-12-06-11-02 - Publié

    - 2026-12-06-11-02 - reject-flattened-changelog-history
        * Refuser le journal aplati et demander sa refonte intégrale avec conservation vérifiée de l’historique avant publication.

## 3.88.0 - 2026-12-06-10-09

    - 2026-12-06-10-09 - mark-artifact-releases-in-changelog
        * Ajouter « Publié » au titre d’une version lorsque CAB prévoit de construire et publier ses artefacts.

## 3.87.0 - 2026-12-06-09-57

    - 2026-12-06-09-57 - stream-project-incident-states
        * Actualiser l’état des incidents au fil des changements Electric du projet et conserver le rafraîchissement HTTP de secours.

## 3.86.3 - 2026-12-06-09-04

    - 2026-12-06-09-04 - open-publication-passage-after-precommit-recovery
        * Ouvrir un passage Publication distinct pour poursuivre les étapes aval après la reprise réussie d’un commit.

## 3.86.2 - 2026-12-06-08-20

    - 2026-12-06-08-20 - allow-publication-changelog-reservation-after-cleanup
        * Vérifier la concordance du changelog local avec le commit attesté après le retrait de l’index de publication.

## 3.86.1 - 2026-12-06-08-00

    - 2026-12-06-08-00 - align-cab-prompts-and-mandates-with-cycle
        * Aligner les prompts de codage sur le Nettoyage avant Publication et les statistiques à la Clôture.
        * Résoudre RDB, DOP et DOPP via le catalogue CAB et distinguer prompts et mandats au cadrage.
        * Aligner le mandat CCAB sur CICD et préserver les variantes locales lors de la mise à jour du corpus.
        * Réserver le journal après le Nettoyage, ouvrir le passage Publication avant l’Action Changelog et reprendre le brouillon conforme si la sélection Git évolue.

    - 2026-12-06-08-00 - reprise-historique-du-journal
        * Le bloc ci-dessous conserve les anciennes rubriques, leur ordre et leurs contenus. Son horodatage date la reprise du journal. Les minutes et identifiants historiques non attestés restent à leur précision d’origine.

        * │ ## Non publié

        * │ - Admettre le runtime Python du paquet CAB dans TED à partir du manifeste
        * │   Debian et qualifier ses modifications sur une copie privée du RUN.

        * │ - Réserver les fichiers à écrire et les ressources exclusives par tentative
        * │   de codage. Restituer automatiquement les baux sans notification aux
        * │   passages d’étape et au scellement de l’étape 12.

        * │ - Ajouter RCF et RCFP pour refactoriser un change archivé ou partiel
        * │   dans un nouveau RUN sous NV. Réinitialiser les tâches et la preuve
        * │   statistique active sur reçu CAB et orienter depuis DOP/DOPP.

        * │ - Ajouter FCM et FCMP pour proposer la factorisation contrôlée des
        * │   archives OpenSpec. Orienter depuis DOP/DOPP et GSCM/GSCMP. Afficher
        * │   les contributions SGS reprises sous leur change d’accueil dans le
        * │   rapport global.

        * │ - Ajouter le nettoyage contrôlé direct NCP et piloté NCPP, et leur
        * │   orientation depuis les diagnostics DOP et DOPP.

        * │ - Centraliser la coordination dans le protocole et le mandat CAB. Faire
        * │   valider le Nettoyage à l’étape 10 par les revalidations RCAM et RCAMP.

        * │ - Exiger un contrat de livraison pour GIT et GITF dès le cadrage d’un RUN.
        * │   Permettre la reprise d’un refus certain avant publication en conservant
        * │   les preuves, l’archive et l’index du RUN.

        * │ - Exécuter les tests dans un atelier sous /tmp, y compris les validations TED,
        * │   puis vérifier le nettoyage avant Publication. Refuser les profils de
        * │   navigateur dans l’arbre Git et le paquet Debian.

        * │ - Autoriser la suppression complète d’un projet dont un RUN importé a une
        * │   clôture vérifiée, en préservant les instantanés SQLite hérités.

        * │ - Comparer les versions TED au prévol, puis aligner les sources et le
        * │   déploiement à la clôture après report des fichiers testés.

        * │ - Autoriser la suppression complète d’un projet après l’arrêt d’un job SGS
        * │   limité à l’indexation de son rapport global, même si ce rapport a divergé.

        * │ - Qualifier le manifeste officiel et le catalogue actif de CAB sous TED
        * │   avec une habilitation bornée et un contrôle des révisions servies.

        * │ - Résoudre les renvois des prompts dans le catalogue CAB et recentrer leur
        * │   index sur le tableau des procédures disponibles.

        * │ - Ajouter GIT et GITF pour publier le change ou le projet sur les forges sans
        * │   artefact. Sous NV, conserver la version courante et publier la branche seule.

        * │ - Appliquer le versionnage du RUN dans le protocole CAB, remettre à zéro
        * │   toutes les composantes qui suivent l’incrément et distribuer le mandat NV.
        * │   CICD et CICDF neutralisent NV, avec priorité au numéro fixé par le développeur.

        * │ - Ajouter le mandat TED pour réaliser et tester sur le déploiement local après prévol, puis reporter le diff testé et revu vers les sources.

        * │ - Afficher et éditer le titre source au début du corps des sections de prompts et de mandats.

        * │ - Afficher le titre source au début du texte de chaque section des modèles distribués.

        * │ - Ajouter le menu Modèles et la consultation par section des quatre modèles embarqués par CAB.

        * │ - Distribuer les quatre modèles du projet `template` dans
        * │   `/usr/share/cab/templates/` avec le paquet Debian.

        * │ - Ajouter le menu DevOps au bandeau, ses cinq rubriques et les sous-pages Go, Java, Node, Python et Rust.

        * │ - Reprendre les vérifications d’archivage lorsque des chemins actifs absents reviennent dans le cadrage après un rattachement attesté.

        * │ - Ajouter le chemin des outils de développement et les valeurs par défaut dans Administration → Projets. Synchroniser les réglages depuis le JSON système vers PostgreSQL et Electric.

        * │ - Accepter le rapport SGS de clôture attesté lors d’une réconciliation
        * │   d’archive, même après son inscription dans Git.

        * │ - Exiger le retrait vérifié des archives autorisées au Nettoyage avant la
        * │   publication, avec preuve des tâches reprises et réconciliation SGS.

        * │ - Ouvrir les dossiers d’export dans Nautilus sur la Debian de CAB.

        * │ - Enregistrer des destinations d’export distinctes pour les mandats et les
        * │   prompts dans PostgreSQL, et ouvrir chacune depuis la page Export.

        * │ - Ajouter la purge confirmée de la Corbeille Actions et le cycle
        * │   d’installation des composants dédiés des mandats dans les comptes Codex
        * │   déclarés. Protéger CAB, CABD, CABU, CCAB et le nouveau mandat PROMPT.
        * │ - Retirer TED du corpus distribué par CAB.
        * │ - Consolider le cycle de vie du catalogue et la distribution PROMPT dans
        * │   l’archive de la Corbeille Actions. Lors d’un retrait déclaré avec conservation,
        * │   SGS vérifie la copie historique et conserve sa contribution et sa provenance.

        * │ - Permettre à CAB de retirer une archive OpenSpec autorisée depuis un RUN ou en administration, puis de recalculer le registre SGS global sur le même reçu. SGS suit la version du paquet CAB.

        * │ - Harmoniser la corbeille et le stylo dans la carte Configuration. Les deux icônes ont les mêmes dimensions et s’affichent sans cadre.

        * │ - Ajouter une corbeille à la configuration des projets. La purge des données
        * │   CAB exige deux validations. La suppression récursive du dossier est
        * │   facultative et bornée à la racine de projets configurée.

        * │ ## 3.65.0

        * │ - Distribuer PROMPT avec CAB et résoudre les procédures du catalogue Actions depuis le projet autorisé. Prendre en charge RDB en mode direct et conserver les alias et variantes numérotées.

        * │ ## 3.62.0

        * │ - Aligner les tableaux Mandats et Prompts sur les Sessions, éditer leurs métadonnées depuis les lignes et naviguer dans les sections Markdown avant de confirmer la version.

        * │ ## 3.61.0

        * │ - Ajouter les onglets Actifs et Inactifs, la corbeille restaurable et l’export commun des prompts et mandats. Uniformiser la version initiale à 0.0.1.

        * │ ## 3.60.0

        * │ - Reprendre la navigation de Projets dans Actions, ouvrir les fiches et la création sur des routes dédiées, et actualiser les versions Markdown dans les tableaux via PostgreSQL et Electric.

        * │ ## 3.59.0

        * │ - Catalogue Actions pour consulter, réviser et exporter les prompts et les mandats Markdown et préparer leur utilisation dans un RUN.

        * │ ## Non publié

        * │ - Écouter sur toutes les interfaces disponibles au port TCP 8790 par défaut. Régler l’adresse et le port dans Administration → Serveur Web → Réseau, avec application au redémarrage.

        * │ - Afficher dans `Te` les tokens d’entrée Codex hors cache, par rôle et dans les cumuls du cycle.

        * │ - Afficher les compteurs de mots et de tokens estimés des mandats et prompts, actualisés via Electric. Ajouter l’édition du Markdown intégral à la fiche Actions.

        * │ - Adapter la typographie du Résumé des étapes du cycle aux profils Mobile, Tablette, HD et Full HD. Les en-têtes et les cellules de ses deux tableaux restent à 12 px à l’échelle de référence.

        * │ - Réduire les interblocages lors de la projection des mesures, préserver le résultat des contrôles locaux démarrés et réconcilier sur preuves les contrôles d’archivage interrompus avant un redémarrage.

        * │ - Afficher la durée et le coût cumulés dans les douze onglets d’étape, ainsi que le coût de chaque itération enregistré dans PostgreSQL et actualisé par Electric.

        * │ - Afficher le cumul des cycles et celui des passages de chaque étape dans le Résumé, et synchroniser via Electric la colonne Coût de chaque itération.

        * │ - Aligner les tableaux des sessions ouvertes et archivées et afficher la durée et le coût de tous les cycles, persistés en base et actualisés via Electric.

        * │ - Afficher la durée, les compteurs et le coût de la dernière itération à la suite du bouton de chaque étape dans le Résumé, et ajouter son coût dans chacun des douze onglets.

        * │ - Activer l’étape 10 Nettoyage des nouveaux RUN. CAB nettoie l’atelier, restitue les bancs et les verrous sur preuves, puis soumet l’inventaire Git à la revue du codeur. La suppression d’un fichier étranger au projet reste soumise à l’accord du développeur.

        * │ - Rétablir l’accès au Résumé et au détail des étapes lorsque le suivi des tokens a déjà été enregistré.

        * │ - Rétablir les coûts du Résumé en écartant les mesures rattachées aux étapes non exécutées et cumuler les coûts de toutes les itérations de chaque étape.

        * │ - Ouvrir automatiquement le suivi des tokens par tentative et rôle dans CAB. Rapprocher les relevés Codex horodatés et afficher les mesures en attente et les attributions indéterminées.

        * │ - Libeller la durée totale du Résumé, préciser les titres et les premières colonnes des deux tableaux et représenter les états des itérations par des pictogrammes accessibles.

        * │ - Placer Raisonnement et LLM après Fournisseurs dans le tableau Agents du Résumé, avec des tarifs alignés sur les coûts des itérations. Regrouper les périodes de même configuration par cycle et afficher LLM dans les tableaux Agents des douze étapes.

        * │ - Afficher dans le Résumé des cycles les coûts par type de tokens, les totaux et les périodes de modèle observées par itération.

        * │ - Corriger la valorisation des tokens Codex lus ou écrits en cache et intégrer la sortie de raisonnement OpenCode au coût de sortie. Exiger une confirmation native du modèle, du raisonnement et des compteurs au début de chaque tentative des nouveaux RUN.

        * │ - Vérifier la collecte des modèles et des tokens à chaque étape, garder Implémentation en attente des compteurs natifs quand du temps agent lui est alloué et ventiler le temps du tableau Actions. Porter les tarifs et coûts à quatre décimales avec des colonnes alignées.

        * │ - Réduire le coût CPU du service CAB en regroupant les événements projet, en évitant les synchronisations de métadonnées inchangées et en bornant les balayages des clôtures historiques et des connecteurs MCP.

        * │ - Horodater l’étape 10 vacante des nouveaux RUN. Produire les statistiques du change puis du projet en fin de Clôture, après la fin attestée du travail, sans commit de clôture. Inclure les rapports admissibles du projet dans le commit de publication.

        * │ - Retirer les pages Archives des menus Projets et Projet. Les sessions archivées sont accessibles dans l’onglet Archivées des pages Sessions.

        * │ - Réactiver les publications du projet après vérification de l’absence du tag Docker de version et de `latest` sur un dépôt GitLab accessible, en conservant la tentative précédente.

        * │ - Aligner les tags du commit à la confirmation d’« Envoyer » sur les trois forges, en affichant les remplacements. Appliquer le style des liens des cartes aux tags d’artefacts et améliorer la vérification des manifestes et les diagnostics de publication Docker.

        * │ - Envoyer les tags du commit avec la branche vers les trois forges, avec aperçu et protection des tags distants. Dans les cartes de forge, afficher les tags de la dernière publication Docker et Debian et permettre d’ouvrir la construction correspondante.

        * │ - Afficher toutes les lignes des tableaux du Résumé et des étapes du cycle dans le détail des sessions, sans pagination ni recherche.

        * │ - Afficher le détail des sessions de codage sur toute la largeur disponible, sans panneau Terminal. L’API de la console isolée reste disponible.

        * │ - Compacter le tableau des modèles avec tarifs sur une ligne, cellules de texte limitées à deux lignes et détail administrateur au clic.

        * │ - Ajouter PROJECT_DB et PROJECT_SPECIFICATIONS à l’éditeur et à la carte Configuration, avec OpenSpec par défaut et les icônes PostgreSQL, Electric et OpenSpec.

        * │ - Réorganiser l’éditeur de projet avec aide par variable, valeurs PostgreSQL instantanées et contrôle de fraîcheur avant écriture. Renommer automatiquement PROJECT_TYPE en PROJECT_LANGUAGES et ajouter PROJECT_FRAMEWORKS.

        * │ - Compacter l’éditeur de projet en deux colonnes responsives et ajouter la rétention Debian et Docker par nombre de versions et durée, cumulables pour les publications manuelles et automatiques.

        * │ - Ouvrir une fiche pleine largeur depuis l’identifiant d’un change et afficher une icône animée pendant l’actualisation dans les deux onglets.

        * │ - Ajouter au menu de chaque projet la page Changes et ses onglets Ouverts et Archivés. Le catalogue se met à jour via Electric, au changement des fichiers OpenSpec surveillés et lors d’une vérification quotidienne. Chaque ligne peut aussi être actualisée à la demande.

        * │ - Rendre les URL fournisseurs cliquables et ouvrir le dernier résultat de catalogue depuis son état. Vérifier les clés API sur demande et toutes les quatre heures à un créneau aléatoire, afficher la dernière réussite et les mesures disponibles, puis choisir aléatoirement parmi les clés valides pour les catalogues authentifiés.

        * │ - Ajouter dans l’Overview Fournisseur la saisie d’une clé API associée avec bouton œil, et intégrer le catalogue OpenAI avec ses tarifs Standard sur un créneau aléatoire par journée UTC.

        * │ - Afficher la dernière construction Debian ou Docker dans la Fabrique, y compris les réussites issues de CICD et CICDF, avec la provenance du reçu et un détail accessible.

        * │ - Autoriser la republication d’un artefact sous un tag existant sur Forgejo, GitHub et GitLab. Après confirmation, conserver la dernière image Docker avec son alias `latest` et les sept dernières versions de chaque paquet Debian et architecture.

        * │ - Stabiliser la taille de la fenêtre de notifications et ajouter **Effacer les messages** après la flèche suivante pour purger les messages de tous les projets et de CAB. Conserver les questions et les reçus.

        * │ - Afficher les tokens écrits dans le cache pour les sessions de codage Codex et OpenCode. Les vues du cycle utilisent Te, Ts, Tr et Tw pour l’entrée, la sortie, la lecture et l’écriture dans le cache.

        * │ - Afficher les refus des actions de Git local et des forges dans leurs Overviews. Distinguer un refus de transfert Git confirmé et détailler les prérequis et reçus de publication Docker.

        * │ - Préremplir « Initialisation du projet » pour le premier commit local et appliquer ce défaut si le message est vide.

        * │ - Ouvrir l’éditeur Overview sans `project.env` et créer le fichier au premier enregistrement. Initialiser aussi le fichier avec les métadonnées disponibles lors de la création d’un projet.

        * │ - Construire et inventorier les images Docker dans la Fabrique indépendamment des forges, avec les tags `latest` et de version. Ouvrir l’Overview pour les demandes refusées et les constructions échouées.
        * │ - Ajouter le choix du sens de synchronisation pour GitLab, Forgejo et GitHub. Une opération incertaine et divergente peut être close sur confirmation de l’état observé pour préparer un nouvel aperçu.
        * │ - Permettre de vérifier un envoi ou une synchronisation de forge dont le résultat est incertain. CAB débloque l’aperçu si les références distantes correspondent exactement à la cible du reçu.
        * │ - Unifier la politique TLS des connexions CAB à GitLab, GitHub et Forgejo, y compris les envois Git et les publications. Retirer le réglage `REMOTE_<FORGE>_SSL_VERIFY` de l’éditeur et de la projection.
        * │ - Ouvrir le diagnostic de la tentative dans l’Overview lorsqu’un rafraîchissement manuel de forge échoue. Appliquer le réglage TLS GitLab à la lecture du dépôt.
        * │ - Accepter tout certificat TLS lors de l’authentification Forgejo et de la vérification du dépôt, quelle que soit la valeur de `REMOTE_FORGEJO_SSL_VERIFY`. La console indique ce mode.
        * │ - Appliquer `REMOTE_GITLAB_SSL_VERIFY` à l’authentification GitLab et à la vérification du dépôt. La console indique quand le certificat TLS n’est pas vérifié.
        * │ - Reprendre le slot de réplication Electric après une mise à jour Debian sur un PostgreSQL localisé, en conservant le WAL et les abonnements.
        * │ - Préciser les échecs DNS, TCP, TLS et HTTP dans la console d’authentification de GitLab, GitHub et Forgejo, y compris lors de la vérification des dépôts.

        * │ ## 3.18.0

        * │ - Catalogues des agents synchronisés par Electric et fichiers comparés par SHA-256 avant chaque réajustement.
        * │ - Rafraîchissement, consultation des fichiers, édition des fournisseurs et administration de la complétion.

        * │ ## 3.17.2

        * │ - Recherche à droite de Dernier dans les tableaux des agents et réglages de Triage alignés dans l’Overview.

        * │ ## 3.17.1

        * │ - Sélecteur de fournisseurs cliquable dans un bloc distinct et catalogue complet lorsque le champ est vide.

        * │ ## 3.17.0

        * │ - Sélection multiple des fournisseurs enregistrée dans les politiques de modèles.
        * │ - Overview des politiques rehaussé et contrôles d’inclusion regroupés.

        * │ ## 3.16.0

        * │ - Tri tarifaire enregistré par politique, résultats numérotés et tri initial de Tous par coût d’entrée croissant.
        * │ - Overview des politiques élargi et réorganisé en deux colonnes.

        * │ ## 3.15.1

        * │ - Actions des politiques après Dernier, exclusions par nom et bornes complètes de lecture et d’écriture du cache.

        * │ ## 3.15.0

        * │ - Recherche instantanée, tri et pages de dix lignes pour les catalogues des agents.
        * │ - Suppression de fournisseurs avec protection des clés liées.
        * │ - Onglets de politiques de modèles persistants et tarifs de lecture et d’écriture du cache.

        * │ ## 3.14.0

        * │ - Rappels d’inactivité déplacés sous Administration → Agents dans un tableau.
        * │ - Pages Agents pour les clés API chiffrées au TPM, les fournisseurs et les modèles, avec import PostgreSQL quotidien et enrichissement depuis models.dev.

        * │ ## 3.13.0

        * │ - Confirmation explicite pour supprimer une session de codage sans preuve de clôture lorsqu’aucune autre protection ne s’y oppose.
        * │ - Nettoyage transactionnel des cycles, passages et mesures propres à la session, avec recalcul des agrégats du change.

        * │ ## 3.12.1

        * │ - Réservation SCM de nouveau disponible, avec contrôle des baux de fichiers concurrents.

        * │ ## 3.12.0

        * │ - Réservations de ressources de 300 secondes, renouvellement à 240 secondes, avis d’échéance et de restitution, et protection des effets à réconcilier.
        * │ - Page Projet Réservations synchronisée par Electric et aperçu de fichiers avec édition sous bail actif.

        * │ ## 3.11.1

        * │ - Cumuls de tokens intégrés au bloc des durées de chaque étape, avec disposition adaptée aux écrans étroits.
        * │ - Totaux de tokens dans Informations et ligne de cumul simplifiée dans Résumé.

        * │ ## 3.11.0

        * │ - Tokens entrants, sortants et lus depuis le cache par action, étape et cycle, avec cumuls de session et de change, détail par rôle et actualisation Electric.
        * │ - Ajout tracé de mandats explicitement autorisés pendant un RUN actif.

        * │ ## 3.10.1

        * │ - Informations de session alignées sur les blocs forge et compteurs persistés servis directement par le détail du RUN.

        * │ ## 3.10.0

        * │ - Synthèse persistée de toutes les itérations de session, diffusée par Electric : cumuls CAB, Agent(s), Attente et durée distincte du dernier cycle.
        * │ - Informations réordonnées et colonne Durée des actions dans les douze étapes, avec unités adaptées.

        * │ ## 3.9.14

        * │ - Bloc Session aligné sur les blocs forge, avec onglets au-dessus du titre, preuves visibles et un sous-onglet par étape du cycle.

        * │ ## 3.9.3

        * │ - Réconciliation sur preuves du dernier rapport rendu obsolète par un archivage, avec conservation des publications déjà achevées et du reçu UNKNOWN.

        * │ ## 3.9.1

        * │ - Reprise sur le même reçu CICDF après un conflit d’index partagé dû uniquement à des rapports CAB attestés. Le plan et l’arbre de code restent figés.

        * │ ## 3.9.0

        * │ - Politique de version de 1 à 7 composantes, avec aperçu et adaptation des tags
        * │   Git locaux dans Overview.
        * │ - Cycle à douze étapes avec accusé de lecture du skill Version et conservation
        * │   des itérations et durées sous le change.

        * │ ## 3.2.26
        * │ - Reprise administrative sous CAS du seul commit échoué avant références, dans la même livraison et sans rejouer version/projection.
        * │ - Résolution automatique des seuls
        * │ - Réconciliation d’une archive OpenSpec déjà couverte par un répertoire parent du mandat.

        * │ - Surveillance Git récursive des projets, file d’analyse globale et délais configurables en base dans Administration / Git.
        * │ - Rattachement des sessions natives aux worktrees enregistrés du même dépôt Git.

        * │ - Confirmation administrative et auditée d’une liaison MCP arrêtée, sans fausse reconnexion, pour débloquer le reçu CABU concerné.
        * │  scalaires de version ; résolutions de code limitées aux blobs et diffs explicitement revus.
        * │ - Échec original conservé, nouvelle tentative corrélée et contrôle du contexte sous verrou avant effet ; états UNKNOWN protégés.

        * │ ## 3.2.25
        * │ - Tableau paginé des incidents de chaque projet et consultation détaillée en lecture seule avec preuves, prise en charge, résolution et déclaration JSON complète.
        * │ - Conservation du registre CCAB existant dans la table PostgreSQL `ccab`, sans perte des identifiants, relations ou baux.

        * │ ## 3.2.24
        * │ - Clôture des RUN canoniques sans faux dossier de change : rapport statistique réel du RUN, projection PG, global et commit terminal vérifié.
        * │ - Visibilité des blocages postérieurs au dossier de preuves ; états UNKNOWN et documents modifiés ou étrangers protégés.
        * │ - Les statistiques de succès des tests restent N/A lorsqu’un bilan ne démontre pas un plain OK sans tests ignorés ou échecs attendus.

        * │ ## 3.2.23
        * │ - Réservation des fichiers identiques à HEAD dans les dépôts core.filemode=false sans normaliser les permissions ni masquer des octets étrangers.
        * │ - Conservation du refus des modes suivis divergents et des configurations instables.

        * │ ## 3.2.22
        * │ - L’invocation CCAB mandate les correctifs CAB sous SCM/CICD, avec OpenSpec, distribution et activation nécessaires, sans confirmations génériques répétées.
        * │ - Admission administrative ciblée de fichiers préexistants explicitement autorisés, avec CAS, reçus idempotents et baseline conservée.
        * │ - Réservation des chemins historiquement dirty désormais réellement propres à HEAD, sans absorption de contenu étranger.

        * │ ## 3.2.21
        * │ - CABU conserve une autorisation de reprise nécessaire par demandeur, UID, instance observée et version, sans confirmation supplémentaire.
        * │ - Révocation auditée et revérification avant reprise native ; reçus, états inconnus et frontières sûres restent protégés.

        * │ ## 3.2.20 — 2026-11-19

        * │ - Récupération autonome d’une publication statistique arrêtée quand fichier et index restent à l’état avant, avec UNKNOWN original conservé et classement FAILED_NO_CHANGE sans rejeu.
        * │ - Umask022 limitée au subprocess de build DIU et modes explicites des seuls payloads publics générés.
        * │ - Prévol CABU des permissions publiques et des versions embarquées du.deb avant APT ; refus des payloads privatisés ou périmés.
        * │ - Acquittement de négociation MCP par le premier appel après initialize réussi, et reprise du seul worker possédé confirmé arrêté sans API frontend ni rejeu métier.

        * │ ## 3.2.19 — 2026-11-19

        * │ - Rattachement autonome du worker MCP réel sur preuves kernel, avec versions inconnues conservées et adoption atomique d'un heartbeat ultérieur, sans rejeu.
        * │ - Distinction explicite entre journal natif lié et connecteur réellement rattaché.
        * │ - Contestation administrative d'une réussite non probante : originaux conservés, preuve exclue et nouvelle révision/exécution obligatoires.
        * │ - Livraison regroupée des évolutions DCAB validées : navigation Projets, métadonnées des commits, listes Sessions/Archives à10lignes et clôture hôte sans livraison.

        * │ ## 3.2.17 — 2026-11-18

        * │ - Clôture achevée ou bloquée retenue jusqu'au dernier commit des statistiques et de BLOCKERS.md éventuel, puis confirmation des envois Git.
        * │ - Tag de version déplacé automatiquement par le moteur vers le commit terminal, avec protection des références locales et distantes.
        * │ - Indexation immédiate des rapports du change et du global, et de BLOCKERS.md attribuable au RUN.
        * │ - Règle centrale sans préfixe v pour les versions du projet, les tags Git et les métadonnées de release ; défaut égal à PROJECT_VERSION.
        * │ - CABU recherche les releases sans construire de préfixe et conserve la lecture compatible des publications historiques.

        * │ ## 3.2.16 — 2026-11-18

        * │ - Instantané Git PostgreSQL au démarrage des nouveaux changes, réservations de fichiers et index isolés par session conservés après archivage.
        * │ - Orchestration Git et builds DIU par CAB, reçus durables, refus de rejeu des effets incertains ; releases DIU différées pour cette livraison.
        * │ - Plugin, skill et commande CICD ; autorisations interprojets génériques et révocables sans modifier l'identité native.
        * │ - Indexation du STATISTICS.md global par CAB après écriture et avant libération de sa réservation.
        * │ - Protection des index et preuves de session contre une suppression prématurée ; suivi de livraison dans la projection projet.

        * │ ## Non publié

        * │ - Réconciliation d’une archive OpenSpec déjà couverte par un répertoire parent du mandat.

        * │ - Surveillance Git récursive des projets, file d’analyse globale et délais configurables en base dans Administration / Git.
        * │ - Rattachement des sessions natives aux worktrees enregistrés du même dépôt Git.

        * │ - Confirmation administrative et auditée d’une liaison MCP arrêtée, sans fausse reconnexion, pour débloquer le reçu CABU concerné.

        * │ - Arrêt des rechargements MCP répétés pendant l’attente de lecture du catalogue client.

        * │ - Réglages responsives propres à chaque page, avec multiplicateurs globaux et mode développeur dans le bandeau.

        * │ - Réglages partagés d’échelle de l’interface et des polices par résolution, synchronisés en temps réel.

        * │ - Correction de l’affichage des sessions et archives en HTTP lorsque le navigateur ne fournit pas crypto.randomUUID.

        * │ - Adaptation de l’interface CAB aux écrans contraints, avec conservation de la
        * │   référence 4K et présentation lisible des sessions et archives sur mobile.
        * │ - Ajout d’un bloc de configuration projet éditable, avec sélection du dossier
        * │   et contrôle de l’unicité de l’identifiant.
        * │ - Édition des forges par projet, stockage chiffré des tokens par le TPM et
        * │   vérification des authentifications avec affichage actualisé par Electric.
        * │ - Réconciliation des configurations MCP des utilisateurs d’agents et
        * │   surveillance permanente des connecteurs CAB avec reprise native protégée.

        * │ ## 3.2.8 — 2026-11-15

        * │ - Compatibilité officielle PostgreSQL17/18 (Trixie/Forky), dépendances Debian
        * │   postgresql et postgresql-common ; référence de cluster dans /etc/cab.
        * │ - Qualification au démarrage et migration logique du seul cluster CAB à frontière
        * │   sûre : sauvegarde, empreintes des tables/séquences, ancien cluster conservé,
        * │   reçu durable et absence de rejeu après interruption ; reprise Electric.
        * │ - Delta indépendant déjà réalisé sur l’interface depuis3.2.7 : navigation et
        * │   catalogue latéral Agents, comptes/configurations MCP, réconciliation des
        * │   sessions techniques et corbeille avec confirmation irréversible et ressources
        * │   partagées explicites. Reprise autonome des tests arrêtés à résultat inconnu,
        * │   sans changer leurs reçus ni les déclarer réussis.

        * │ ## 3.2.7 — 2026-11-14

        * │ - Correction du plan de finalisation Debian : le profil enrôlé codex-cli est
        * │   accepté et reçoit ses plugins, skills et commandes dans son compte dédié.
        * │ - Reciblage tracé vers le patch immédiatement suivant après CABU FAILED,
        * │   avec contrat et reçu initiaux conservés, sans rejeu ni modification métier.
        * │   UNKNOWN, revue, gel, baux et livraison déjà prouvée restent protégés.
        * │ - Les écritures atomiques conservent les modes existants et le postinst ne
        * │   normalise plus les répertoires de configuration/état déjà présents.
        * │ - Le reçu de contrôle natif distingue l'attente initiale du dispatch effectif.

        * │ ## 3.2.6 — 2026-11-14

        * │ - Rechargement MCP par API native prioritaire : socket du véritable app-server
        * │   Codex/Codex CLI et API OpenCode V2 ; admission durable, identité d'instance,
        * │   frontière sûre et aucun rejeu après effet indécis. Migration additive0017.
        * │ - Préparation du daemon natif par compte, lanceur Codex et vérification du
        * │   raccordement réel ; première adoption requise des clients déjà ouverts en stdio.
        * │ - Connecteur `codex-cli` dédié, profil root distinct du Codex du compte ade.
        * │ - Accès effectifs de l'OS sans refus ni normalisation des modes POSIX existants.
        * │   Les révisions de sources portent sur le contenu ; les anciens reçus restent intacts.
        * │ - Agents : versions CLI depuis GitHub et version de l'application Codex depuis
        * │   le paquet chatgpt et son dépôt APT, avec cache quotidien aléatoire séparé.
        * │ - git devient une dépendance du paquet Debian.

        * │ ## 3.2.5 — 2026-11-13

        * │ - Révision autonome et idempotente du seul argv d'un contrôle récupérable,
        * │   par son codeur direct ou piloté, avec empreinte attendue et justification.
        * │ - Historique complet et révisions monotones : aucun ancien succès réactivé,
        * │   aucune modification des critères, exigences, producteurs ou décisions réservées.
        * │ - Actions de finalisation explicites et requêtes indécises identifiées ; un
        * │   ancien RUN admissible est orienté vers le contrat normal, sans migration implicite.
        * │ - Migration additive0016 ; API/MCP/CLI et skill CAB partagent le même parcours.

        * │ ## 3.2.4 — 2026-11-13

        * │ - Arrêt du seul moteur MCP enfant : sortie gracieuse, TERM/KILL configurables,
        * │   identité vérifiée et pidfd ; refus sur requête indécise et politique indisponible.
        * │ - Audit technique des tentatives, versions de relais distinctes du moteur chargé.
        * │ - Projection Electric minimale et abonnement partagé pour les versions MCP sur
        * │   Agents et à gauche d'API, boule verte et texte vert gras, sans reload du document.

        * │ ## 3.2.3 — 2026-11-13

        * │ - Relais MCP stdio stable Codex/OpenCode : moteur rechargeable à frontière sûre,
        * │   notifications de catalogue et acquittement vérifié sans rejeu d'appel métier.
        * │ - Registre authentifié par processus/génération et reçu CABU distinguant paquet
        * │   installé, reconnexion en cours et reprise native requise des anciens clients.
        * │ - Attente CABU indépendante du moteur remplacé ; paramètres, SID/RUN et reçus
        * │   conservés. Activation native du rafraîchissement Codex sans écraser un false.

        * │ ## Unreleased

        * │ - Finalisation : autorisation administrative locale et traçable d'un contrôle existant sur l'hôte, sans modifier l'isolation des autres contrôles.

        * │ - Agents : menu latéral alimenté par un catalogue PostgreSQL, avec sélection de la fiche de chaque agent.

        * │ - CABU via MCP : job système autonome, agnostique aux comptes, sans sudo client ;
        * │   OK et version après installation, santé et finalisation vérifiées.
        * │ - Contrôle GitHub en arrière-plan et cache partagé24h ; étiquette Mise à jour
        * │   dans le bandeau et page /administration/update avec bouton manuel permanent.
        * │ - Précontrôle des versions embarquées avant préparation : corrige la divergence
        * │   de plugins qui empêchait la finalisation de3.2.0.


        * │ - Nouvel accueil `/projects/<ID>` : maison, nom, version, étiquettes PROJECT_TYPE
        * │   et cartes Forgejo/GitHub/GitLab ; Sessions utilise désormais `/sessions`.
        * │ - Affichage immédiat depuis les métadonnées en base, puis relecture de
        * │   project.env en arrière-plan et mises à jour externes via Electric.
        * │ - Lecture littérale filtrée, secrets exclus et projection publique dédiée ;
        * │   une absence ou erreur du fichier est signalée sans bloquer l’accueil.

        * │ ## 3.2.2 — 2026-11-13

        * │ - Contrat immutable par RUN et registre de preuves authentifiées, sans couplage
        * │   à un outil de publication. Capture des checks CAB et mises à jour CABU corrélées.
        * │ - Dossier assemblé par CAB, revue réservée préservée en piloté, périodes et
        * │   statistiques finalisées puis CLOSED11 sans soumission finale du LLM.
        * │ - Attentes explicites, preuves périmées et effets inconnus protégés ; reprise
        * │   sans rejeu et sans migration implicite des anciens RUN.

        * │ ## 3.1.4 — 2026-11-13

        * │ - Réévaluation et clôture normales automatiques sur revue, archive et preuves
        * │   valides ; périodes ouvertes, effets inconnus et baux restent bloquants.
        * │ - Diagnostic services/imports : étape11 réconciliée sur snapshot terminal
        * │   authentifié, état et IMPORT_PROTECTED distincts sans levée de protection.
        * │ - Icônes Réévaluer/clôturer et Archiver, confirmation historique explicite ;
        * │   page /projects/<ID>/archives et table dédiée conservant RUN/SID/preuves.

        * │ ## 3.1.3 — 2026-11-13

        * │ - Clôture historique explicite des RUN directs archivés : inspection des preuves,
        * │   confirmation liée à leur empreinte, autorisation développeur et audit durable.
        * │ - Reçus historiques distincts d'une acceptation normale ; aucun test inventé ou
        * │   rejoué. Effets incertains, baux, périodes ouvertes et preuves périmées protégés.

        * │ ## 3.1.2 — 2026-11-13

        * │ - L’atelier ne monte pas un fichier cadré supprimé : absence réelle préservée,
        * │   aucune recréation ou permission ajoutée, liens non sûrs toujours refusés.

        * │ ## 3.1.1 — 2026-11-13

        * │ - Le hash d’un périmètre existant enregistre explicitement un fichier supprimé,
        * │   sans le recréer ni élargir le mandat : compatibilité de la suppression SGS.md.
        * │ - Contrôles de chemins, liens, source modifiée et empreinte des reçus maintenus.

        * │ ## 3.1.0 — 2026-11-13

        * │ - SGS intégré au service CAB : fichiers locaux des changes seuls maîtres,
        * │   catalogue complet par projet et projections PG avec révisions/métriques.
        * │ - Synchronisation inotify, rattrapage aléatoire12–24h, génération/amendement
        * │   automatique en activité et après archive ; global concaténé créé si absent.
        * │ - Réservations PG durables, publications atomiques sous UID légitime ; aucun
        * │   nouveau verrou fichier ni registre JSON global. Amendements manuels préservés.
        * │ - Changes ouverts sans session recensés normalement sans rapport artificiel.
        * │ - CLI/skills statistiques allégés ; écritures SGS locales retirées, route CAB.

        * │ ## 3.0.7 — 2026-11-13

        * │ - Résolution du journal actif par l’index natif Codex, SID exact, en lecture seule
        * │   sous le compte du codeur ; prise en charge des fichiers suffixés de reprise.
        * │ - Reprise explicite et contrôlée de liaison, avec historique, même SID/RUN et
        * │   refus si période ouverte, effet en cours, gel ou source non indexée.
        * │ - Compteurs anciens/non actualisés indisponibles plutôt que zéro ; garde appliqué
        * │   aussi à la lecture des périodes déjà enregistrées.
        * │ - Segmentation pilotée OpenCode qualifiée sur fixture, sans aval d’orchestrateur.

        * │ ## 3.0.6 — 2026-11-13

        * │ - Périodes statistiques persistées par change/RUN/SID ; un contexte actif par
        * │   SID, bascule autonome, pause/reprise et reçus idempotents.
        * │ - Agrégation multi-RUN et multi-sessions par écarts natifs bornés ; durée active
        * │   sans doubler les temps simultanés, absence/reset/source remplacée explicites.
        * │ - Export SGS du change avec couverture et empreintes ; les anciens totaux de
        * │   session ne sont plus exposés comme métriques propres au RUN ou au change.

        * │ ## 3.0.5 — 2026-11-13

        * │ - Résolution native publique limitée au SID Codex et à son jour, sans ouverture
        * │   des autres conversations, disponible en prévol sans RUN.
        * │ - Rattachement automatique compatible avec la source explicite, répétable sans
        * │   nouvel effet ; CLI/MCP et procédure des clients déjà chargés documentés.
        * │ - Préservation des identités, sessions et tests DIU ; diagnostics sûrs en cas
        * │   d’absence, ambiguïté, lien, propriétaire ou identité divergents.

        * │ ## 3.0.4 — agents et identifiants de projets

        * │ - Déplacer Agents vers /agents, après Administration dans le bandeau ; conserver
        * │   une redirection de /administration/agents et retirer son entrée latérale.
        * │ - Suivre les releases stables OpenCode 2.x, même si GitHub Latest pointe sur 1.x.
        * │ - Détecter les transports MCP par pipes et sockets Unix et les rattacher au
        * │   programme parent ; conserver les profils et connexions existants.
        * │ - Distinguer Codex intégré au bureau du binaire Codex CLI : chemins, versions et
        * │   activités propres, connecteur et profils partagés sans duplication.
        * │ - Utiliser l’identifiant métier unique dans les liens projets, par exemple
        * │   /projects/pixs, sans modifier les PK, relations ou contrats internes CAB.
        * │   Les anciennes adresses restent compatibles et deviennent canoniques.

        * │ ## 3.0.3 — finalisation Debian et suivi des sessions

        * │ - Finaliser CABU automatiquement depuis postinst après contrôle du service,
        * │   sans téléchargement, appel récursif à APT ou réinstallation du paquet.
        * │ - Mutualiser ce parcours avec cab update : reçu durable, verrou et reprise par
        * │   profil ; les contenus inchangés ne réexécutent pas les commandes natives.
        * │ - Fournir et activer plugins CAB/CCAB/CABU, leurs skills et commandes pour les
        * │   comptes configurés, root compris ; conserver les extensions tierces et sessions.
        * │ - Présenter OpenCode et Codex côte à côte : binaire installé, activité, transport
        * │   MCP observé, chemins en lecture seule et versions GitHub en cache quotidien.
        * │ - Retirer la mention de cab.json des sous-pages Administration.
        * │ - Normaliser projects/runs/sessions/changes et mémoriser les tâches dans
        * │   change_tasks, avec reprise des identités et relations historiques.
        * │ - Afficher étape et tâches réalisées dans les sessions, ouvrir un détail par RUN
        * │   avec les onze étapes, les preuves et les inconnues explicites. Lire tasks.md
        * │   actif ou archivé sans assimiler les cases cochées à la validation du RUN.

        * │ ## 3.0.2 — clients non root

        * │ - Corriger les droits des seuls runtimes publics extraits du paquet Debian,
        * │   indépendamment des modes du build et de l’umask : dossiers0755, fichiers0644
        * │   ou0755 pour les exécutables. Conserver les droits privés des états et secrets.
        * │ - Qualifier l’import Python et l’exécution sous un autre UID, ainsi que le refus
        * │   d’une archive altérée avant remplacement. Le delta fonctionnel depuis3.0.0
        * │   reste décrit dans l’entrée3.0.1 ci-dessous.
        * │ - Conserver dans la livraison le socle AGENTS.md1.2 et CODING_RULES.md0.1 validé.

        * │ ## 3.0.1 — delta depuis 3.0.0

        * │ - Réconcilier publiquement le mandat d’un RUN direct après archivage OpenSpec,
        * │   avec contrôle propriétaire, digest optimiste, idempotence et audit ; conserver
        * │   SID/RUN/génération, gel, métriques et reçus, sans rejeu d’effet.
        * │ - Rendre les erreurs d’admission et les reçus absents lisibles dans les clients
        * │   MCP, sans assimiler une réponse perdue à une absence d’effet.
        * │ - Ajouter la navigation horizontale Accueil/Administration/Projets, un accueil
        * │   vide et des menus latéraux au bord gauche, avec cinq sections d’administration.
        * │ - Afficher les chemins, états et versions d’OpenCode/Codex CLI et les déclarations
        * │   MCP sans exposer les secrets ; distinguer déclaration et connexion non sondée.
        * │ - Persister thème clair/sombre et taille des polices dans la table configuration ;
        * │   déplacer le zoom dans Administration/Interface et conserver le thème au bandeau.
        * │ - Administrer cab.json avec secrets masqués, sauvegarde privée et révision ;
        * │   recharger la journalisation à chaud et différer les paramètres techniques au redémarrage.
        * │ - Ajouter le catalogue projects, la création POSIX idempotente et les pages par ID,
        * │   sans déplacer les projets existants ; configurer racine, compte et groupe dans /etc/cab.
        * │ - Sérialiser le premier amorçage CSRF du client Web pour éviter les refus de connexion lors des chargements parallèles.
        * │ - Corriger l’authentification via proxy par des hôtes et origines CSRF configurables,
        * │   sans couplage à une machine ; conserver cookies, jetons et contrôle des origines.
        * │ - Clarifier le parcours bootstrap et accepter le mot de passe choisi sans politique
        * │   additionnelle, selon la configuration validée de cette interface administrateur.
        * │ - Corriger les parents d’ateliers directs sous umask privée : groupe du projet,
        * │   permissions 0770 et accès des codeurs, sans modifier les dossiers RUN existants.
        * │ - Inclure les migrations non destructives des tables configuration et projects,
        * │   ainsi que les intégrations, skills, commandes et paquet Debian correspondants.

        * │ ## 3.0.0 — plateforme système

        * │ - Service root unique, PostgreSQL17 indépendant, domaine Django et contrat OpenAPI.
        * │ - Initialisation Web exclusive sur8790, frontend TanStack et suivi Electric.
        * │ - Mandats et coordination autonomes, ateliers pilotés sous/tmp, reçus durables.
        * │ - Paquet Debian DIU, intégrations Codex minimes, journald configurable et reload.
        * │ - Migration historique protégée et mise à jour sans réarmement des effets.

        * │ ## Non publié — compatibilité des permissions

        * │ - Étendre la création en 0770 et la lecture des modes compatibles aux états,
        * │   verrous, credentials, communications inter-UID, statistiques et reprises CAB.
        * │ - Accepter les permissions de groupe sur le reporting du broker, ses reçus
        * │   externes et le fichier d'hôtes connus ; créer les nouveaux fichiers de ce
        * │   périmètre en 0770 et conserver les anciens modes privés compatibles.

        * │ ## 2.7.1 — 2026-11-11

        * │ - Compléter l’objectif de la spécification canonique external-test-execution générée
        * │   lors de l’archivage ; 25 spécifications validées en mode strict.
        * │ - Comportements fonctionnels de la 2.7.0 conservés.

        * │ ## 2.7.0 — 2026-11-11

        * │ - Coordination courante déléguée aux codeurs, notifications ciblées, migration
        * │   explicite et transport broker/contrôleur inter-UID ; aucune décision intermédiaire.
        * │ - Sérialisation des opérations partagées, attentes persistantes, cycles exposés.
        * │ - Bancs externes SSH déclarés et réservés : exécution autonome, artefacts contrôlés,
        * │   credentials traités localement, reçus durables et restitution après nettoyage/vérification.
        * │ - Reçus complets résolus depuis les requestId et diagnostics de soumission bornés.
        * │ - Amendements CAB/CCAB préparés par la session CCAB intégrés sans réécriture.

        * │ ## 2.6.0 — 2026-11-11

        * │ - Mandat autonome du change : choix nécessaires tranchés avant codage, exécution
        * │   et corrections sans validation intermédiaire, quatre exceptions explicites.
        * │ - Commandes isolées avec chemins réservés RW, reçus persistants sans rejeu et
        * │   revue finale liant critères, tests et révision avant intégration.
        * │ - Supervision passive du profil autonome ; compatibilité des RUN historiques.


        * │ ## Non publié

        * │ - Attester automatiquement les échecs de prévol externe avant transport et
        * │   permettre la réconciliation propriétaire des intentions historiques prouvées,
        * │   sans faux reçu ni rejeu ; exposer le refus d’effet externe non résolu.
        * │ - Qualifier la collecte native SGS avant et après handoff avec un collecteur
        * │   isolé, en conservant les zéros et les mesures indisponibles sans double compte.

        * │ ## 2.5.8 - 2026-11-11

        * │ - Synchroniser les versions internes et contrats de distribution pour permettre l’activation du correctif publié en 2.5.7.

        * │ ## 2.5.7 - 2026-11-11

        * │ - Permettre le retrait contrôlé d’une opération approuvée lorsque son accès dédié a été annulé avant attribution, en conservant les preuves et les reçus incomplets.

        * │ ## 2.5.6 - 2026-11-11

        * │ - Réconcilier une annulation native après des refus ultérieurs strictement prouvés, sans rejouer de permission ni modifier les autres demandes.

        * │ ## 2.5.5 - 2026-11-10

        * │ - Accepter les jobs d’atelier normalisés en 2770 pour le groupe qualifié, créer leurs reçus en 0770 et autoriser la publication SGS en 0770.

        * │ ## 2.5.4 - 2026-11-10

        * │ - Clarifier l’examen coordonné des bancs de test autorisés et la portée des preuves avant un blocage d’environnement.

        * │ ## 2.5.3 - 2026-11-09

        * │ - Consolider les instantanés natifs des rapports de coordination et leur nettoyage SGS vérifié, sans double comptage.

        * │ ## 2.5.2 - 2026-11-09

        * │ - Exposer les capacités de l’adaptateur commun de coordination directe et pilotée sans création de magasin.
        * │ - Harmoniser les responsabilités et frontières techniques ; le codeur ACSP relaie au parent et les politiques propres aux mandats restent applicables.
        * │ - Qualifier les quatre couples de modes en CLI et conserver les contrôles de notification, pause et résultat incertain.

        * │ ## 2.5.1 - 2026-11-09

        * │ - Accepter la clé HMAC locale en `0770` pour le groupe vérifié et coordonner ses droits avec DIU ; les accès aux autres comptes restent refusés.

        * │ ## 2.5.0 - 2026-11-09

        * │ - Clarifier les chemins de retrait et de libération d'accès ainsi que le statut d'une lecture native tronquée ; aligner les tests sur les exigences existantes.
        * │ - Ajouter une boîte locale transactionnelle pour les avis de dépendances entre sessions, les protections de pause et la clôture ciblée ; qualifier le transport sur un serveur Codex isolé. L'intégration des prompts et l'authentification cryptographique des processus d'un même compte restent distinctes.
        * │ - Compléter la reprise ciblée d'une migration CABU avant copie et la vérification des artefacts broker avancés.

        * │ ## 2.4.43 - 2026-11-08

        * │ - Permettre le nettoyage SGS d’un change clos lorsque seul un autre RUN possède une session native non vérifiée.

        * │ ## 2.4.42 - 2026-11-08

        * │ - Aligner les unités systemd distribuées sur la version du paquet afin de permettre la préparation CABU.

        * │ ## 2.4.41 - 2026-11-08

        * │ - Reprendre la vérification d’un nettoyage déjà appliqué en conservant les approbations non attribuées et leurs événements.
        * │ - Vérifier le reçu et l’identité du propriétaire avant de rattacher le broker au nettoyage en cours.

        * │ ## 2.4.40 - 2026-11-08

        * │ - Accélérer la projection de nettoyage en évitant les parcours et constructions redondants.
        * │ - Reprendre le même reçu propriétaire après interruption de la projection avec les services 2.4.35.

        * │ ## 2.4.39 - 2026-11-08

        * │ - Préserver les événements des approbations conservées et identifier les événements reconstruits depuis le magasin.
        * │ - Ignorer les sentinelles dans la portée effective et permettre la reprise ciblée après redémarrage des services.
        * │ - Rétablir les services des autres RUN si une projection est refusée avant application.

        * │ ## 2.4.38 - 2026-11-08

        * │ - Permettre un diagnostic propriétaire en lecture seule et conserver les approbations non attribuées pendant le nettoyage d’un lot.
        * │ - Retirer la copie SGS d’un change clos sans réimporter ses anciens relevés, en préservant les autres changes et les rapports source.
        * │ - Amorcer le nettoyage indépendant par brique, avec refus d’un RUN actif et reprise ciblée.

        * │ ## 2.4.37 - 2026-11-08

        * │ - Encadrer la reprise d’un nettoyage de lot figé après disparition du broker propriétaire, avec contrôle préalable des identités et des RUN protégés.

        * │ ## 2.4.36 - 2026-11-08

        * │ - Exclure les chaînes sentinelles des identités de nettoyage unitaire sans affaiblir la protection des RUN pairs.

        * │ ## 2.4.35 - 2026-11-08

        * │ - Documenter l’ajout d’un snapshot natif gelé sans créer de session fictive ni compter deux fois les mesures.

        * │ ## 2.4.34 - 2026-11-08

        * │ - Conserver une copie distincte des rapports complétés lors d’une reprise, avec vérification des copies antérieures.

        * │ - Cibler la clôture SGS sur la seule session directe et conserver les checkpoints et liaisons des pairs.
        * │ - Maintenir la garde pour un historique piloté du même RUN jusqu’à qualification de son autorité.

        * │ ## 2.4.33 - 2026-11-08

        * │ - Expurger les désignations résiduelles des preuves historiques en conservant leur structure et les empreintes avant/après.

        * │ ## 2.4.32 - 2026-11-08

        * │ - Retirer les copies et instantanés historiques concernés par le protocole local retiré.

        * │ ## 2.4.31 - 2026-11-08

        * │ - Accélérer la lecture des sessions directes du moniteur en évitant le recalcul des statistiques.
        * │ - Retirer deux copies locales obsolètes du protocole.

        * │ ## 2.4.30 - 2026-11-08

        * │ - Retirer les mentions de l’ancien protocole local et neutraliser le propagateur historique ; les références CAB distribuées restent l’autorité.
        * │ - Aligner le contrôle de version de la commande CABU sur la distribution.

        * │ ## 2.4.29 - 2026-11-08

        * │ - Afficher conjointement les sessions CAB directes enregistrées dans SGS et les RUN pilotés, avec diagnostic de disponibilité SGS.

        * │ ## 2.4.28 - 2026-11-08

        * │ - Documenter le diagnostic des méthodes d’atelier masquées par la politique du SID et leur autorisation ciblée.

        * │ ## 2.4.27 - 2026-11-08

        * │ - Rendre explicite la route de décision orchestrateur et sa reprise sur le même requestId.

        * │ ## 2.4.26 - 2026-11-08

        * │ - Valider les preuves CCAB avant mise en outbox et permettre la correction ciblée des preuves invalides d’une entrée historique.

        * │ ## 2.4.25 - 2026-11-08

        * │ - Préciser le schéma natif write et le JSON compact utilisé pour son empreinte, avec un vecteur de vérification synthétique.

        * │ ## 2.4.24 - 2026-11-08

        * │ - Qualifier le retrait d’un tour terminé sans effet, rejeté avant le tour suivant et confirmé ensuite par un poll natif exact.

        * │ ## 2.4.23 - 2026-11-08

        * │ - Aligner la commande SGS sur la distribution et vérifier les versions des commandes CAB, CABU, SGS et CCAB avant livraison.

        * │ ## 2.4.22 - 2026-11-08

        * │ - Permettre l’ajout en lecture de l’atelier propre à un RUN dans un manifeste protégé, sans changer la validation des écritures projet.

        * │ ## 2.4.21 - 2026-11-08

        * │ - Distinguer un reçu de rejet absent d'un reçu invalide, sans présumer de l'absence d'effet.

        * │ ## 2.4.20 - 2026-11-08

        * │ - Maintenir les briques CAB lors du redémarrage d'OpenCode et vérifier la nouvelle identité, le broker et les sessions avant reprise sans rejeu.
        * │ - Détecter les règles de session qui bloquent les appels MCP nécessaires et autoriser la coordination ciblée CCAB entre projets sans sollicitation répétée.
        * │ - Qualifier la récupération d'un rejet antérieur au redémarrage et distinguer les essais d'atelier confinés et lectures tronquées des écritures projet.

        * │ ## 2.4.20 - 2026-11-07

        * │ - Maintenir les services CAB pendant un redémarrage OpenCode et vérifier l'instance, le broker et chaque session avant reprise.
        * │ - Détecter au prévol les règles de session qui bloquent les appels MCP CAB et autoriser la coordination ciblée entre déclarant et correcteur CCAB, même entre projets.
        * │ - Distinguer les essais d'atelier confinés et les lectures tronquées d'un write refusé ; qualifier son reçu exact après disparition vérifiée de l'ancien PID.

        * │ ## 2.4.19 - 2026-11-07

        * │ - Permettre la vérification ciblée d'un reçu de rejet pour une réconciliation propriétaire, même si d'autres enveloppes sont illisibles.

        * │ ## 2.4.18 - 2026-11-07

        * │ - Permettre la clôture CCAB sans correctif et le nettoyage des entrées traitées, individuellement, par lot ou globalement sous contrôle.

        * │ ## 2.4.17 - 2026-11-07

        * │ - Aligner toutes les versions internes et les composants distribués sur la livraison corrective ; le tag 2.4.16 conserve des métadonnées 2.4.15 et ne doit pas être activé.

        * │ ## 2.4.16 - 2026-11-07

        * │ - Préserver l'intégrité des reçus natifs lors du nettoyage ciblé ; les anciens reçus sans identité restent conservés.

        * │ ## 2.4.15 - 2026-11-07

        * │ - Projeter le marqueur statistique du seul effacement courant sans toucher aux pairs.

        * │ ## 2.4.14 - 2026-11-07

        * │ - Interdire once pour une permission shell décomposée tout en conservant son observation et son rejet.

        * │ ## 2.4.13 - 2026-11-07

        * │ - Corréler les permissions shell à ressources multiples et stabiliser leur observation.

        * │ ## 2.4.12 - 2026-11-07

        * │ - Filtrer et paginer les demandes de validation par RUN et SID.

        * │ ## 2.4.11 - 2026-11-07
        * │ - README recentré sur la présentation et l’utilisation courante, sans historique de versions.
        * │ - Documentation de la sérialisation des annotations de réparation hors état persistant.

        * │ ## 2.4.10 - 2026-11-07
        * │ - Conserver les entrées de dictionnaire des RUN protégés malgré les collisions de clés.
        * │ - Réparation additive vérifiée sur les empreintes antérieures, sans reprise d’effet.

        * │ ## 2.4.9 - 2026-11-07
        * │ - Résoudre les dépendances depuis OpenSpec, sans conférer d’autorité à l’historique CAB ; conserver les contrôles sémantiques et techniques.
        * │ - Profil de récupération5 sous empreinte et reçu signés, avant CABU9.

        * │ ## 2.4.8 - 2026-11-07
        * │ - Conservation primaire des pairs en cas de collision historique de SID/opération ; sentinelles textuelles non identifiantes exclues du lot.

        * │ ## 2.4.7 - 2026-11-07
        * │ - Conservation des références textuelles historiques des RUN protégés, sans altérer leurs approbations.
        * │ - Qualification propriétaire des anciennes sauvegardes retirées ; reprise du même reçu43/8.

        * │ ## 2.4.6 - 2026-11-07

        * │ - Conserve les identités secondaires partagées et réconcilie la rétention avant application sur le même reçu, sans élargir les RUN ciblés.
        * │ - Qualifie helper6/runtime5 et le redémarrage natif autorisé, puis renouvelle le transfert à une frontière de registre vérifiée.
        * │ - Offre le retrait RECONCILED des accès non émis par le propriétaire, sans sortie de token et avec les gardes ordinaires.
        * │ - Impose l’atelier en priorité : justification LXC/Docker par le codeur, décision de l’orchestrateur.
        * │ - Isole les statistiques des pairs lors d’une purge et marque les dernières révisions natives contradictoires N/A/partielles au lieu de bloquer toute consultation ; une révision ultérieure lève ce diagnostic.
        * │ - Permet la suppression explicite d’une copie statistique historique, sans réimport automatique ni effacement du rapport métier.


        * │ ## 2.4.5 - 2026-11-07

        * │ - Nettoyage par lot de RUN fermés explicitement sélectionnés, avec exclusions protégées et inventaire de tous leurs contextes/aliases, sans réouvrir les RUN ni modifier leurs résultats métier.
        * │ - Réutilise transaction, propriétaires, candidats hachés/réancrage et certificat ; préserve sessions partagées, rapports, statistiques historiques et RUN actifs.
        * │ - Permet l’entretien SGS sans rapport fictif lorsqu’aucune liaison native n’existe ; conserve la preuve durable pour toute télémétrie native supprimée.
        * │ - Ajoute au rapport SCM2.4.4 la trace cumulative de sa fenêtre native exclue, sans en compter les mesures dans ses agrégats, pour réconciliation officielle.


        * │ ## 2.4.4 - 2026-11-07

        * │ - Expose les outils, interpréteurs et bibliothèques déclarés dans DEVOPS.md dans l’atelier RO, avec préfixes de runtime et liens nécessaires.
        * │ - Publie le catalogue et l’empreinte de l’inventaire, signale les ressources indisponibles/protégées et actualise les nouveaux essais sans rejouer les reçus existants.
        * │ - Conserve réseau isolé, projet RO, atelier propre RW, secrets et pairs protégés ; Docker/LXC/PostgreSQL et périphériques passent par leurs voies CAB existantes.


        * │ ## 2.4.3 - 2026-11-07

        * │ - Sépare le scope d’autorisation immuable et la portée effective attestée par le broker, avec vérification/certificat des deux sans élargir les RUN.
        * │ - Stocke les candidats après projection dans des fichiers privés hachés ; le reçu reste compact, les anciens lecteurs refusent avant écriture et les candidats altérés sont rejetés.
        * │ - Compacte le reçu et retire les candidats temporaires avant redémarrage, en conservant reprise et preuve de préservation des pairs.

        * │ ## 2.4.2 - 2026-11-07

        * │ - Projette les listes historiques d’identifiants onceAcknowledged/restoredAccesses en préservant les booléens, l’ordre et les éléments des pairs, avec le réancrage de continuité existant.
        * │ - Récupère un STOPPING antérieur à la projection : vérifie la clôture/les liaisons, NativePID et services, recapture leurs PID sur le même reçu sans rollback ni nouvel effacement.

        * │ ## 2.4.1 - 2026-11-07

        * │ - Reprend les reçus d’effacement propriétaires signés jusqu’à128Mio avec la même borne en écriture et lecture ; garde signatures, UID, liens et scope, sans réécrire les candidats déjà appliqués.
        * │ - Recherche les identifiants littéraux en un passage avec détection des recouvrements, pour réduire la durée de vérification du journal partagé sans relâcher la preuve d’absence.
        * │ - Précise la forme JSON littérale des appels d’atelier et l’attribution d’une barrière de transport à sa transaction courante ; suit les incidents C12/PA01 dans CCAB avec résolutions individuelles.

        * │ ## 2.4.0 - 2026-11-07

        * │ - Autonomie du codeur dans le change et son atelier isolé `.cab-tests/<change>/<RUN>/` ; validation préalable des écritures projet hors atelier et du web, validation des résultats par l’orchestrateur.
        * │ - SGS permanent sous systemd : collecte native Codex/OpenCode, modèles et raisonnement horodatés, métriques natives et cache distincts, outbox reprise sans agent, import et conservation des rapports archivés.
        * │ - CCAB permanent avec plugin, skill et commande : incidents FIFO, lots justifiés, baux de traitement et résolutions individuelles coordonnées avec les déclarants.
        * │ - Effacement terminal réparti sous chaque UID, reprise des transactions scellées, conservation des pairs et des incidents encore nécessaires ; rapports durables avant purge et nettoyage de l’atelier propre.
        * │ - Web Monitor : statistiques exclusivement SGS, incidents CCAB, contenu des archives réellement conservées et suppression explicite par le développeur ; mode Codex direct sans OpenCode fictif.
        * │ - CABU : paquet complet contrôlé, activation vérifiée de SGS/CCAB et des moniteurs directs déjà actifs, sous-reçu reprenable sans redémarrage des services conformes ni rejeu des effets métier.
        * │ - Contrat versionné accessible au codeur, cadrages cohérents avec les huit catégories, préparation locale des empreintes et révisions exactes, lectures bornées et collecte quantitative par lots.

        * │ ## 2.3.10 - 2026-11-06

        * │ - Lecture stricte des reçus terminaux historiques sans nativeResult pour l’effacement, sans mutation des opérations ni résultat inventé ; tests ciblés et certificat legacy identifiant les unités qualifiées.

        * │ ## 2.3.9 - 2026-11-06

        * │ - Prévol et revue explicite de l’effacement d’un change multi-RUN/multi-owner ; attributions revalidées à prepare/seal, gate final et jobs désarmés exigés, aucune réécriture des propriétaires ni suppression des pairs.

        * │ ## 2.3.8 - 2026-11-06

        * │ - Masquage des jetons des accès actifs/restaurés dans les GET publics ; stockage, POST propriétaires, fencing, once et libérations préservés. Tests HTTP et consignes de diagnostic distribuées.

        * │ ## 2.3.7 - 2026-11-06

        * │ - Reprend une migration interrompue avec registre privé sans manifeste seulement
        * │   sous empreinte exacte de source validée et capturée dans le même reçu.
        * │ - Vérifie les collisions runtime, conserve les données et preuve d’adoption,
        * │   protège l’autorité et la reprise ; aucun écrasement sur divergence.
        * │ - Conserve les exclusions locales CAB après synchronisation du .gitignore
        * │   template et adopte la règle commune /.cab-tests/.

        * │ ## 2.3.6 - 2026-11-06

        * │ - Reprend les reçus classiques sans forcer managed-release, y compris les
        * │   résidus de repli et le broker avancé dont le code est vérifié et audité.
        * │ - Transporte les sondes de port par carrier scellé, lié au permit exact, sans
        * │   longue recopie par le modèle ; fraîcheur, deux once et protections préservées.
        * │ - Documente la provenance d’instance, le SID homonyme et la reprise CLI cadrée.

        * │ ## 2.3.5 - 2026-11-06

        * │ - Prévol du lecteur cible sur copie privée avant migration legacy, reprise
        * │   vérifiée du même reçu ROLLBACK_FAILED et repli fidèle à l’activité initiale.
        * │ - Diagnostics filtrés du lecteur et du repli ; aucun reset ni rejeu de once.
        * │ - Corrige la sonde qui scellait les sockets API tiers, en conservant une paire
        * │   pertinente stable et les contrôles d’identité, terminal et processus.

        * │ ## 2.3.4 - 2026-11-06

        * │ - Corrige les faux candidats de la sonde native : ancêtres attestés et client
        * │   interactif avec preuve de filiation, exécutable, terminal et TCP apparié.
        * │ - Expose des diagnostics bornés et maintient les gardes, les deux sondes et
        * │   l’incertitude historique. Aucun kill ni accès libéré par le correcteur.

        * │ - Retraite propriétaire seule des préparations rejetées d’ancienne génération/SID, sans permission ni identité réécrite.
        * │ - Corrélation des appels de mandats indépendants sous preuves terminales, sans ignorer les frontières ambiguës.
        * │ - Port local en timeout : preuve de reboot postérieur et deux sondes natives du SID courant, résultat historique conservé inconnu.
        * │ - Documentation des récupérations et des diagnostics snapshot-only ; SGS distribué conservé.

        * │ ## 2.3.2 - 2026-11-06

        * │ - Nettoyage statistique intégré à l’effacement terminal CAB après le rapport et les sessions natives, avec préservation des pairs et vérification après restauration.

        * │ - CHANGE indépendant de la récupération globale ; succès individuel conservé en cas d’échec du delta optionnel.
        * │ - Preuves sur stdin, candidat propre au rapport et ressources REPORT bornées, avec lecture des anciennes réservations.
        * │ - Rapports anciens et variantes identifiées amendés sans doublon ni restructuration ; identités d’agents libres.
        * │ - Suivi initialisé avant les tâches pour codeurs et orchestrateurs, avec sources disponibles et inconnues explicites.
        * │ - Toutes les versions distribuées alignées sur2.3.2 ; aucune activation de service ajoutée.

        * │ ## 2.3.1 - 2026-11-05

        * │ - Clôture documentaire du change de statistiques réutilisables : archivage, qualification et publication 2.3.0 distingués des disponibilités des forges.
        * │ - Maintien du rapport statistique individuel et de l’historique ; un delta global impossible reste signalé sans bloquer la clôture, conformément à SCM.
        * │ - Versions de distribution alignées sur 2.3.1 ; aucun nouveau service ni activation CABU.

        * │ ## 2.3.0 - 2026-11-05

        * │ - Moteur Python SGS réutilisable, skill embarqué CAB et commande `/SGS`.
        * │ - Interface CLI/JSON agnostique des agents et orchestrateurs, sessions directes ou pilotées ; requêtes QUERY sans mutation et identités d’agents libres.
        * │ - Rapports de change avec historique, archivage ou arrêt pour dépendance ; global reconstruit manuellement et maintenu par delta en session de codage.
        * │ - Contributions exactes et sourcées, revue des formes narratives, import public CAB borné, comptage lexical et publication récupérable sous verrou.
        * │ - Aucun service, pilotage, quota ou accès aux états privés déclenché ; Python 3.11+ sans dépendance externe.
        * │ - Web Monitor : carte Statistiques avec version et disponibilité du moteur, vérification VERSION bornée et aucun contrôle de service.
        * │ - Régressions préexistantes réconciliées : garde HMAC à la préparation, racines fichiers du nettoyage, fixtures V2 et identité publique du moniteur ; preuves historiques préservées.

        * │ ## 2.2.40 - 2026-11-05

        * │ - Effacement terminal ciblé après nettoyage OC, transaction authentifiée et reprise sans restauration des données effacées.
        * │ - Réancrage HMAC du journal partagé, préservation des pairs et certificat externe avant retrait des derniers reçus CAB.
        * │ - Retrait qualifié de PREPARED/REJECTED sans émission et de APPROVED dont le parent seulement référencé est RELEASED.
        * │ - Catalogue du moniteur limité aux changes référencés après le premier cleanup, afin de ne pas réimporter un change BLOQUÉ.

        * │ ## 2.2.27 - 2026-11-04

        * │ ## 2.2.39 - 2026-11-05

        * │ - Prévalidation par langage des payloads rendus et constantes sensibles aux échappements.
        * │ - Rapports de build sérialisés avec JSON strict, distinction artefact construit/rapport échoué et reprise sans rebuild implicite.
        * │ - Documentation distribuée uniquement, runtime inchangé hors versions.

        * │ ## 2.2.38 - 2026-11-05

        * │ - Skill/plugin/commande : diagnostic autonome par cas, sans relecture globale.
        * │ - Sources courantes,policy couvrante,digests programmatiques,formes de données et clôture broker après retrait.
        * │ - Terminalité liée au gate selon la spécification, sans confondre BLOCKED de diagnostic et fin métier. Aucun runtime fonctionnel changé.

        * │ ## 2.2.37 - 2026-11-05

        * │ - Contrat : révisions effectives héritées et transport scellé des scripts composés même courts.
        * │ - Refus légitimes, retrait qualifié et nouvelle unité documentés ; aucune garde runtime modifiée.

        * │ ## 2.2.36 - 2026-11-05

        * │ - Notification : délai dédié10s sous lease15s ; lectures2s conservées.
        * │ - Tests HTTP retardés et expiration sans décision, procédure distribuée et reprise exacte.

        * │ ## 2.2.35 - 2026-11-05

        * │ - Résultat de RECONCILE_PENDING_APPROVALS lié à la décision/terminal/livraison réellement confirmés ; absence de rétablissement marquée FAILED dans réponse et registre.
        * │ - Clôture manuelle contradictoire refusée en succès, observations filtrées conservées, budgets et reçus historiques inchangés.

        * │ ## 2.2.34 - 2026-11-05

        * │ - Projection des calls write et de leurs reçus ACK existants, même sans événement de journal.
        * │ - Retrait Write V2/path+content sous preuve de rejet exacte, sans rendre l’input divergent exécutable ; parent et libération séparée conservés.

        * │ ## 2.2.33 - 2026-11-05

        * │ - Retrait propriétaire de l’unique membre d’un accès dédié HELD après rejet natif avant once ; parent conservé, puis libération ordinaire déléguée sous reçu distinct.
        * │ - Gardes natives/ACK/identité/empreinte conservées, aucune exposition de token ni normalisation d’input.

        * │ ## 2.2.32 - 2026-11-04

        * │ - Libération owner release-access après perte du token par compactage : route ordinaire, token lié en interne, empreinte vérifiée, aucun secret public.
        * │ - Quarantaine, restauration, effets inconnus et gardes natives restent bloquants ; aucun bail de test libéré implicitement.

        * │ ## 2.2.31 - 2026-11-04

        * │ - Recommandation de notification qualifiée par sous-état : lease expirée, retry FAILED ou diagnostic mixte ; aucune récupération exécutée par le diagnostic.
        * │ - Procédure owner et bail HELD non restauré clarifiés, sans suppression de protection ni nouveau droit métier.

        * │ ## 2.2.30 - 2026-11-04

        * │ - Retrait propriétaire d’un shell/edit refusé avant once avec parent seulement référencé ; parent et protections conservés sans attachement rétroactif.
        * │ - Entrées exactes et preuve ACK204 maintenues ; clarification du nom MCP projeté depuis Code Mode.

        * │ ## 2.2.29 - 2026-11-04

        * │ - Accord permanent de restauration ASK bornée dans le protocole, skills, plugin et commandes ; aucune nouvelle sollicitation humaine par session.
        * │ - Autorité explicite liée au plan, gardes SDK et protections maintenues ; aucun changement moteur hors version.

        * │ ## 2.2.28 - 2026-11-04

        * │ - ASK effectif : audit des grants sauvegardés, garde avant émission et maintenance API ciblée avec reçu privé.
        * │ - Revue READ_ONLY : enfant non attaché avec parent référencé conservé ; aucune permission rétroactive fabriquée.

        * │ Reconnaissance lexicale bornée du wrapper d’annulation native : blancs légaux
        * │ hors chaînes acceptés, programme/données inchangés. Diagnostics MCP purs
        * │ séparés de la preuve, sans nouveau cancel ni décision ; wrappers opaques,
        * │ effets supplémentaires et divergences restent bloquants. Contrat distribué aligné.

        * │ ## 2.2.26 - 2026-11-04

        * │ Qualification des read natifs V2 terminés et sans mutation comme observations
        * │ pendant le retrait d’un edit/shell refusé. Provenance dérivée, input borné,
        * │ statut/executed et troncature contrôlés. Outils inconnus, lectures non prouvées
        * │ et effets supplémentaires conservés comme gardes ; parent et once inchangés.

        * │ ## 2.2.25 - 2026-11-04

        * │ Retrait isolé d’un edit refusé attaché : preuve edit existante admise et
        * │ historique d’ancien SID toléré seulement CANCELLED sans native/résultat/once.
        * │ Enfant courant annulé sans modifier parent, APPROVED, tokens/fencing, autres
        * │ opérations ou baux. Émission cross-SID et gardes natives inchangées.

        * │ ## 2.2.24 - 2026-11-04

        * │ Réconciliation propriétaire autonome : client API avant demande d’appairage,
        * │ portée du résumé access-reconciliation-required et choix ciblé des voies
        * │ existantes. Skill, plugin, commande et références cohérents ; aucune nouvelle
        * │ sollicitation humaine pour une procédure déjà autorisée. Gardes inchangées.

        * │ ## 2.2.23 - 2026-11-04

        * │ Accord permanent explicite de récupération MCP CABU bornée, distribué dans les
        * │ skills CAB/CABU, références du plugin et commandes. Aucune nouvelle demande
        * │ par reçu admissible ; frontières, intention unique et preuves conservées.
        * │ Aucun changement moteur hors versions, aucun élargissement métier.

        * │ ## 2.2.22 - 2026-11-04

        * │ Reprise autonome des refus transitoires run-transition-in-flight pendant
        * │ décision ou acquisition, même après un instantané STABLE. Grille, skill,
        * │ commande et référence d’admission reliés ; mêmes identités, recontrôles et
        * │ limites de reprise explicites. Aucun changement moteur hors versions.

        * │ ## 2.2.18 - 2026-11-04

        * │ **Assertion readonly du chemin de discovery**

        * │ ## 2.2.21 - 2026-11-04

        * │ Grille de décision du pilotage, parcours court de soumission littérale et
        * │ clarification décision/acquisition/once. Preuves et autorité explicites pour
        * │ les états connus et cas inconnus ; projections, fraîcheur, reprises et hash
        * │ d’outil distingués. Skill, commande, plugin et cadrages cohérents. Aucun moteur
        * │ ni garde fonctionnelle modifiés ; versions distribuées alignées.

        * │ ## 2.2.20 - 2026-11-04

        * │ Readiness broker absente explicitement transitoire503, sans faux NOT_ADMITTED.
        * │ Retrait propriétaire d’une préparation sans décision sur preuve NOT_ADMITTED
        * │ native exacte et fraîche, sans accès ni effet. Terminal conservé, reçu durable,
        * │ nouveau mandat avec identifiants neufs. Contrat distribué et tests complétés.

        * │ ## 2.2.19 - 2026-11-04

        * │ Retrait propriétaire ciblé du shell refusé avant once attaché à un parent HELD.
        * │ Preuve native ACK204 exacte, double frontière, historique APPROVED et protections
        * │ du parent conservés. Staging suivant possible sans effacer la protection ni rejouer
        * │ la commande. Skill, plugin, commande et cadrages complétés.

        * │ - Une assertion unique sur variable.items[0].path peut précéder le retour MCP
        * │   littéral, si son chemin de catalogue fixe correspond exactement à ce call.
        * │ - Le client qualifie aussi les messages simples entre quotes simples, sans
        * │   interpréter du JavaScript arbitraire ni modifier les données du mandat.
        * │ - La structure réelle PA01 est vérifiée par GET ; le scénario natif isolé
        * │   prouve la projection anticipée sans réémettre une demande métier.

        * │ ## 2.2.17 - 2026-11-04

        * │ **Projection native du préambule await search**

        * │ - Le binding const d’une discovery readonly accepte await optionnel avant
        * │   le retour direct du call MCP littéral, dès son état running.
        * │ - La notification peut être corrélée sans attendre la fin de l’appel bloquant ;
        * │   entrée, metadata, code et troncature restent contrôlés strictement.
        * │ - Aucun effet métier, nouveau endpoint ou relâchement des permissions.

        * │ ## 2.2.16 - 2026-11-03

        * │ **Shell APPROVED sans accès lié**

        * │ - Le contrat distribué décrit la composition ordinaire acquisition/clôture
        * │   RECONCILED pour un shell refusé avant once, si le manifeste reste courant
        * │   et disjoint ; pas de sollicitation du correcteur pour ce parcours qualifié.
        * │ - Scope, révisions, identités, preuves natives et protections restent opposables.
        * │   Aucun moteur, endpoint, annulation broker ou permission n’est ajouté.

        * │ ## 2.2.15 - 2026-11-03

        * │ **Retrait autonome APPROVED avec accès HELD**

        * │ - Le contrat distribué dirige le propriétaire vers locks/release RECONCILED
        * │   pour une unité obsolète approuvée, protégée par HELD mais jamais émise.
        * │ - Procédure conditionnelle reliée au skill, à la commande, à l’index et aux
        * │   références de reprise ; preuve fraîche, jeton privé et résultat vérifié.
        * │ - Distinction avec withdraw-unissued, WAITING/STALE, effet incertain et ancien
        * │   PENDING ; aucun changement de route, de moteur, de once ou de protection.

        * │ ## 2.2.14 - 2026-11-03

        * │ **Gardes persistés du changement de session**

        * │ - Une récupération ou transition modèle déjà persistée interdit le handoff,
        * │   y compris après redémarrage sans requête en cours.
        * │ - Une candidate readonly peut actualiser sa readiness après mise à jour dans
        * │   le même SID ; seule la dernière observation qualifiée fait preuve.
        * │ - Aucun changement des décisions, accès, once ou effets historiques.

        * │ ## 2.2.13 - 2026-11-03

        * │ **Changement de session de pilotage avec historique protégé**

        * │ - API distincte de handoff dans le même RUN, liée au propriétaire, au checkpoint
        * │   et à deux frontières natives stables ; journal durable et rejeu idempotent.
        * │ - Les opérations, décisions, once, accès et réservations historiques conservent
        * │   leurs identités ; les anciens SID deviennent non exécutables.
        * │ - Reprise du checkpoint après interruption sans effet natif. Après utilisation
        * │   du nouveau journal, reprise en avant ; pas de downgrade du registre.

        * │ ## 2.2.12 - 2026-11-03

        * │ **Retirer une validation après refus natif edit vérifié**

        * │ - Le diagnostic expose les edits et leurs reçus ;le retrait non émis accepte
        * │   un unique edit avorté lié au reçu privé ACK204 et à deux frontières stables.
        * │ - La décision APPROVED historique reste conservée. Aucun nativeResult, once
        * │   ou NO_EFFECT inventé ;aucune empreinte approuvée corrigée rétroactivement.

        * │ ## 2.2.11+codex.20261103164239 - 2026-11-03

        * │ **Clarifier l’authentification du pilote**

        * │ - GET sans authentification401 et client CAB authentifié200 sont distingués.
        * │ - Le credential est consommé localement sans valeur transmise au modèle ;le
        * │   SID existant est vérifié avant d’envisager une récupération.
        * │ - Révision documentaire :aucun fichier runtime ou commande canonique modifié.

        * │ ## 2.2.11 - 2026-11-03

        * │ **Transformer les faux positifs qualifiés en cadrage durable**

        * │ - Une référence canonique distingue catalogue Codex/OpenCode, preuve historique,
        * │   statut agrégé, versions chargées, échec métier et garde de sécurité légitime.
        * │ - Le skill, l’index et la commande orientent vers cette référence au diagnostic.
        * │   Les enseignements généralisables complètent le contrat sous SCM ;aucune
        * │   hypothèse, garde contournée ou autorisation métier supplémentaire introduite.

        * │ ## 2.2.10 - 2026-11-03

        * │ **Refuser une permission shell décomposée avec un reçu privé**

        * │ - Le rejet vérifie son identité native indépendamment de la garde d’exécution.
        * │   Une cible shell multipartie reste refusée pour once ;son rejet conserve
        * │   INTENT/ACK204, identité de processus et protection contre le rejeu incertain.
        * │ - Le refus natif ne modifie pas rétroactivement la décision du mandat ;la
        * │   réconciliation et la libération restent des étapes propriétaires distinctes.

        * │ ## 2.2.9 - 2026-11-03

        * │ **Préserver la reprise et les créations privées**

        * │ - Le contrôleur et le superviseur démarrent avec un umask privé0077, même si
        * │   le shell utilise0002. Les checkpoints recréés restent0600 ;le verrou public
        * │   explicitement0775 conserve la coordination avec les anciens contrôleurs.
        * │ - Les répertoires privés0700 protégeaient déjà ces données. Ce correctif
        * │   n’ajoute aucune barrière métier ni changement de droits projet.

        * │ - Une renotification identique ne remplace plus l’objet restauré et ses preuves.
        * │   Après décision du propriétaire, la validation restaurée peut acquérir son
        * │   accès normal et transmettre once à la permission exacte, sans rejeu du mandat.

        * │ ## 2.2.8 - 2026-11-03

        * │ **Lire le registre réel pendant la migration**

        * │ - Le précontrôle de migration utilise le lecteur JSON runtime borné à64Mio,
        * │   plutôt que le lecteur d’artefacts4Mio. Les limites HTTP ne changent pas.
        * │ - La première tentative2.2.7 a échoué avant coupure ; aucune migration ou
        * │   activation n’a été déclarée. Le correctif conserve les mêmes garanties,
        * │   les états pendants et les fichiers projet0775.

        * │ ## 2.2.7 - 2026-11-03

        * │ **Admissions résilientes et stockage privé hors projet**

        * │ - Une enveloppe Code Mode brute completed/error=true avec request_validation completed conserve la corrélation de son input exact, sans décision, accès ou permission implicite.
        * │ - Un résultat natif NOT_ADMITTED de la même identité reste terminal et ne peut être réadmis. Les inputs divergents, troncatures et appels exécutants supplémentaires restent refusés.
        * │ - Le mandat natif recommande le retour direct du payload littéral ; les identités refusées ne sont jamais réutilisées. Le résultat final d’un wrapper ne suffit pas à attribuer la cause de sa première notification.

        * │ - Une visibilité native retardée conserve le même PENDING avec503 transitoire et un diagnostic filtré ; les phases connues du wrapper et de l’appel MCP restent indépendantes.
        * │ - Les états privés quittent les projets ; DIU et les fichiers projet restent en0775. CABU migre les checkpoints et validations attestées, vérifie RUN/opérations/once, puis active le nouveau stockage. Le premier reçu reste explicitement LEGACY ; une interruption après copie reprend en avant sans rejouer la commande ni restaurer un ancien registre.

        * │ ## 2.2.6 - 2026-11-03

        * │ **Réutiliser les preuves closes dans un historique long**

        * │ - Une validation PREPARED/approved jamais émise peut être retirée par son propriétaire, avec double frontière stable et sans fabriquer de refus natif ou NO_EFFECT.

        * │ - La clôture revue d’un terminal peut réutiliser les anciens reçus DONE du même RUN/contexte/propriétaire : les deux refus aborted déjà réconciliés ne bloquent plus automatiquement la nouvelle lecture.
        * │ - Les anciennes parties sont revérifiées par identité, commande, code et antériorité, puis référencées dans le nouveau reçu ; une partie inconnue, modifiée ou non réconciliée reste refusée. Aucun once ou NO_EFFECT n’est fabriqué.
        * │ - Le protocole précise que le contrôleur transmet et journalise once, et détaille la continuation sur un port compatible quand une ancienne sonde n’établit pas la quiescence. Priorité explicite à l’autonomie et au cache de prompts LLM mesuré.

        * │ ## 2.2.5 - 2026-11-03

        * │ **Réconcilier les frontières de validation manquantes**

        * │ - Le propriétaire peut restaurer la même validation PENDING après une lecture native fraîche, sans décision, nouvelle demande ou permission créée.
        * │ - Une lecture native terminée peut être clôturée en coordination après revue épinglée, avec issue explicite NATIVE_TERMINAL_OBSERVED_PERMISSION_UNVERIFIED : aucune once, nativeResult ou absence d’effet inventée.
        * │ - Les intentions et reçus permettent les reprises après réponse perdue et redémarrage ; les identités, sources, révisions et effets contradictoires restent protégés.

        * │ ## 2.2.4 - 2026-11-03

        * │ **Reprises autonomes dans le périmètre validé**

        * │ - L’orchestrateur décide, revoit et valide les reprises dans le change ; l’aperçu distingue politique à installer et décision réellement hors périmètre, sans sollicitation humaine automatique pour une preuve technique manquante.
        * │ - Les refus natifs programmatiques conservent intention et ACK204 privés, sans commandes ni secrets ; une réponse incertaine n’est pas renvoyée.
        * │ - Une validation non consommée peut être annulée sur revue bornée de lecture, refus audités et annulation native stable, en conservant approved et l’issue historique indéterminée. Les wrappers de transport relus ne masquent ni admission réelle ni outil exécutant.
        * │ - Un port quarantiné peut être réconcilié sur deux sondes natives indépendantes, instance antérieure prouvée et scope relu, sans sortie historique ni NO_EFFECT fabriqué ; l’ancienne once reste acquittée.
        * │ - Une extension additive disjointe du manifeste conserve les générations, jetons et protections existants. Les nouvelles opérations gardent leurs propres mandats et permissions.

        * │ ## 2.2.3 - 2026-11-02

        * │ **Confirmation de l’arrêt réel du contrôleur**

        * │ - CABU reconnaît un contrôleur arrêté avec MainPID=0, que systemd le classe inactive ou failed. L’ancien code de sortie 78 ne fait plus expirer un transfert déjà scellé.
        * │ - L’adoption du certificat reste obligatoire ; ni failed avec PID vivant, ni deactivating, ni un transfert absent ou divergent ne prouvent une transition réussie.

        * │ ## 2.2.2 - 2026-11-02

        * │ **Arrêt CABU préservant l’autorité du registre**

        * │ - CABU termine d’abord le seul processus principal du contrôleur avant l’arrêt du groupe systemd, pour permettre le scellement du transfert avec son helper flock encore vivant. L’unité distribuée utilise KillMode=mixed.
        * │ - Une page native réduite pour taille excessive ne réduit plus toutes les pages suivantes ; les bornes de réponse et de pagination restent inchangées, sans retour partiel.
        * │ - Une passe de réconciliation réutilise un snapshot natif par session et génération au lieu de relire tout l’historique pour chaque opération. Une clôture continue d’exiger une seconde lecture stable indépendante.

        * │ ## 2.2.1 - 2026-11-02

        * │ **Annulation native après approbation et bootstrap cohérent**

        * │ - Une validation approuvée encore PREPARED, sans entrée native ni accès, peut être clôturée sur preuve native exacte CANCELLED/OC stable. La décision historique reste conservée, sa réponse exécutable est retirée ; aucune permission once n’est rejouée.
        * │ - Les événements de fin native déclenchent aussi cette réconciliation, sans redémarrage obligatoire.
        * │ - Le bootstrap du moniteur déduit la version attendue du manifeste du paquet installé ; CABU compare également la révision complète des plugins.

        * │ ## 2.2.0 - 2026-11-02

        * │ **Continuité, récupération et CABU court**

        * │ - La restitution d’un bail de test nettoyé dépend de ses propres opérations et accès ; une quarantaine sur une ressource disjointe du même RUN conserve ses protections sans retenir ce bail.
        * │ - Les validations et décisions sont persistées ; les observations reprennent leur curseur et déclarent les lacunes. Une coupure SSE seule ne change plus l’issue de toutes les opérations.
        * │ - Un transfert contrôlé et consommable une seule fois conserve les protections des baux et accès ; un crash ou reçu divergent garde la restauration protégée historique.
        * │ - Les shells background explicitement approuvés sont suivis par leur shellID natif jusqu'à une fin exacte, sans fermeture déduite d'un idle ou d'un timeout historique.
        * │ - La récupération expose portée, preuves et actions qualifiées par propriétaire, avec politique explicite et reçus idempotents ; un défaut privé d'un RUN n'arrête pas les pairs.
        * │ - CABU prépare à chaud, préserve les composants conformes et bascule seulement les groupes nécessaires ; une readiness reprise exige le même broker prouvé et conserve son horodatage natif.
        * │ - Le contrat et les commandes se chargent par branche, AGENTS.md provient du template et les mesures INPUT/OUTPUT/cache conservent leur couverture ; aucune économie de facturation n'est inventée.
        * │ - Un incident récupérable ne crée plus automatiquement un chat de correctif ; les clôtures et autorisations de communication restent respectées.
        * │ - Le programme est qualifié et archivé dans `2026-11-02-track-background-shell-lifecycle` ; les publications et versions opérationnelles restent vérifiées séparément de la qualification source.

        * │ ## 2.1.81 - 2026-11-02

        * │ **Quarantiner un shell timeout sans libérer son port**

        * │ - Un timeout shell natif sans shellID/exit garde l’opération et son verrou write en quarantine après double preuve native stable.
        * │ - Le même RUN peut acquérir un accès read sur ce port pour un contrôle autorisé ; les écritures et les RUN étrangers restent bloqués.
        * │ - La quarantine ne termine pas l’opération, ne conclut pas NO_EFFECT et ne rejoue jamais once.
        * │ - CAB/CABU, broker, contrôleur, superviseur, moniteur, plugins, commandes et cadrages partagent 2.1.81.

        * │ ## 2.1.80 - 2026-11-02

        * │ **Récupérer un accès HELD restauré après redémarrage**

        * │ - Le prévol owner/RUN-scoped expose l’accès HELD sans token ni contenu natif.
        * │ - La réconciliation vérifie les décisions durables, l’historique natif stable, l’inactivité de session, l’absence de permission, les révisions et les conflits avant de renouveler fencing/token sur le même accès.
        * │ - Un reçu idempotent permet la reprise sans réacquisition ni rejeu de `once`; les accès incertains, conflits et effets possibles restent protégés.
        * │ - CAB, CABU, broker, services, plugins, commandes et cadrages partagent 2.1.80.

        * │ ## 2.1.79 - 2026-11-02

        * │ **Ignorer les événements après le watermark terminal NO_EFFECT**

        * │ - La preuve terminale NO_EFFECT est limitée aux trois messages du tour assistant d’origine.
        * │ - Un événement V2 non corrélé au message est ignoré uniquement s’il porte une séquence durable strictement supérieure au watermark conservé ; les événements à la frontière ou sans séquence restent bloquants.
        * │ - Les gardes d’identité, permissions, session idle, transcript/journal stable et révisions restent inchangées.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.79.

        * │ ## 2.1.78 - 2026-11-02

        * │ **Borner NO_EFFECT au tour natif d’origine**

        * │ - Une activité read-only dans un tour ultérieur ne bloque plus la preuve terminale antérieure ; les parties et événements du tour d’origine restent strictement qualifiés.
        * │ - Les gardes d’accès, permission, callID, `once`, session idle, transcript/log stables et révisions inchangées restent obligatoires.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.78.

        * │ ## 2.1.77 - 2026-11-02

        * │ **Réconcilier un bail de test restauré sans ancien token**

        * │ - Le prévol read-only scelle le RUN, le bail HELD, ses opérations terminales et la frontière native sans révéler de token. Le propriétaire exact peut réconcilier un bail USED après redémarrage sans ancien token ; CAB renouvelle token/fencing et garde les mêmes ressources HELD.
        * │ - La récupération terminale NO_EFFECT peut examiner une opération approuvée existante alors qu’un bail test disjoint est encore restauré, sans créer d’accès ni rejouer `once`.
        * │ - Toute activité, permission, opération native incertaine ou divergence conserve les protections ; les baux ne sont jamais déclarés inutilisés par absence de preuve.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.77.

        * │ ## 2.1.76 - 2026-11-02

        * │ **Récupérer un tour terminal sans effet sous readiness bloquée**

        * │ - Une décision approuvée reste irrécupérable tant que le transcript terminal, le journal synchronisé et l’absence d’effets ne sont pas prouvés deux fois.
        * │ - La voie NO_EFFECT invalide l’accord local, puis clôt uniquement l’accès concerné sans avancer les révisions ; toute permission, activité, divergence ou opération sœur maintient UNKNOWN.
        * │ - Le cas exact peut être réconcilié pendant qu’un autre RUN bloque la readiness globale ; aucun autre chemin de récupération n’est élargi.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.76.

        * │ ## 2.1.75 - 2026-11-02

        * │ **Lier les commandes Code Mode à clé JSON**

        * │ - Le binder reconnaît la clé `"commands"` sérialisée par JSON.stringify en plus de la propriété JavaScript non quotée.
        * │ - Les clés dupliquées, bindings divergents et expressions dynamiques restent bloqués.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.75.

        * │ ## 2.1.74 - 2026-11-02

        * │ **Cibler l’historique natif dans la location de session**

        * │ - Chaque page de messages V2 reçoit explicitement la location de la session dans `x-opencode-directory`.
        * │ - Les tests vérifient la pagination lorsque la location de session diffère de la location par défaut du client.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.74.

        * │ ## 2.1.73 - 2026-11-02

        * │ **Réconcilier l’annulation native imbriquée Code Mode**

        * │ - Le contrôleur retrouve `request_validation` dans un wrapper Code Mode complet et non tronqué.
        * │ - Une annulation imbriquée n’est clôturée qu’avec le code littéral exact, la découverte et l’appel unique `cancel_approval`, les identités terminales concordantes et un double transcript stable.
        * │ - Les appels supplémentaires, contenus divergents et wrappers incomplets restent protégés sans décision ni `once`.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.73.

        * │ ## 2.1.72 - 2026-11-05

        * │ **Fiabiliser le suivi des permissions et validations**

        * │ - La cause `NONE` est normalisée comme absence de cause et ne bloque plus un RUN sain.
        * │ - Le contrôle d’inactivité ne lit que les permissions de la session concernée ; une permission étrangère mal formée n’empêche plus sa libération.
        * │ - Une validation annulée par OpenCode peut être close après preuve terminale stable, sans créer de décision ni libérer un effet natif.
        * │ - Les causes réelles et les gardes de readiness restent inchangées.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.72.

        * │ ## 2.1.71 - 2026-11-05

        * │ **Réserver les environnements de test malgré des accès disjoints**

        * │ - Les réservations LXC/Docker ne sont plus bloquées par les seuls accès actifs disjoints du même RUN.
        * │ - Les accès recouvrants, les réservations de test existantes et leurs gardes restent protégés.
        * │ - CAB/CABU, broker, services, plugins, commandes et cadrages partagent 2.1.71.

        * │ ## 2.1.70 - 2026-11-05

        * │ **Continuer CABU après déconnexion broker confirmée**

        * │ - Une reprise enfant avec `brokerState=disabled` est admise uniquement via un
        * │   reçu parent superseded dont l’identité OpenCode et la déconnexion sont
        * │   vérifiées.
        * │ - Les états MCP incertains et les brokers locaux divergents restent refusés ;
        * │   aucun reload global ni changement de RUN n’est effectué.
        * │ - CAB/CABU, composants, plugins, commandes et cadrages partagent 2.1.70.

        * │ ## 2.1.69 - 2026-11-05

        * │ **Restaurer sans perdre les leases actives en conflit**

        * │ - Le contrôleur conserve les accès actifs restaurés, même si leurs ressources
        * │   se recouvrent ; ils restent protégés contre `once`.
        * │ - Les nouvelles acquisitions conflictuelles restent en `WAITING` et les accès
        * │   disjoints continuent, sans effacer ou fusionner de lease existante.
        * │ - CAB/CABU, composants, plugins, commandes et cadrages partagent 2.1.69.

        * │ ## 2.1.68 - 2026-11-05

        * │ **Récupérer CABU en avant après rollback contrôleur incomplet**

        * │ - Une reprise liée au reçu exact `ROLLBACK_FAILED` peut déployer une source
        * │   publiée au moins aussi récente, après vérification d’identité et d’empreintes.
        * │ - Les reçus 2.1.67 de rejet natif sont normalisés vers le schéma compatible ;
        * │   les nouvelles empreintes restent dans un champ durable déjà supporté.
        * │ - La reprise préserve OpenCode, les données RUN et l’ancien reçu sans recharger
        * │   toutes les locations.
        * │ - CAB/CABU, les composants, plugins, commandes et cadrages partagent 2.1.68.

        * │ ## 2.1.69 - 2026-11-05

        * │ **Préserver les accès actifs conflictuels après restauration**

        * │ - Le contrôleur restaure les leases actifs déjà persistés au lieu de refuser
        * │   l’ensemble du registre lorsqu’ils se chevauchent.
        * │ - Chaque lease restaurée reste protégée contre `once` ; les nouveaux conflits
        * │   attendent et les ressources disjointes continuent.
        * │ - CAB/CABU, composants, plugins, commandes et cadrages partagent 2.1.69.

        * │ ## 2.1.68 - 2026-11-05

        * │ **Reprendre CABU après rollback contrôleur incomplet**

        * │ - Une reprise en avant du reçu exact `ROLLBACK_FAILED` vérifie la publication,
        * │   l’identité OpenCode et les empreintes, conserve les sauvegardes et lie le
        * │   nouveau reçu sans rechargement global des locations.
        * │ - Les empreintes de rejet 2.1.67 sont normalisées vers un schéma du registre
        * │   déjà lisible par la version précédente ; les nouvelles écritures y restent
        * │   compatibles.
        * │ - CAB/CABU, composants, plugins, commandes et cadrages partagent 2.1.68.

        * │ ## 2.1.67 - 2026-11-02

        * │ **Réconcilier les rejets natifs après échec de notification**

        * │ - Le contrôleur relit deux fois le transcript exact et quiescent avant de
        * │   restaurer un rejet natif `CGPT` localement perdu.
        * │ - Le registre persiste le rejet, l’empreinte filtrée et l’état `CANCELLED`
        * │   atomiquement, sans accès, permission, commande ni `once`.
        * │ - Le même reçu est restauré de façon idempotente après redémarrage ; toute
        * │   divergence ou activité native conserve le mandat indécis.
        * │ - CAB/CABU, les composants, plugins, commandes et cadrages partagent 2.1.67.

        * │ ## 2.1.66 - 2026-11-02

        * │ **Lier le requestId Code Mode aux métadonnées natives**

        * │ - Le parseur borné accepte un identifiant variable uniquement dans le champ
        * │   `requestId`, en liant sa valeur à l’unique appel natif `request_validation`.
        * │ - La corrélation compare les identités structurées sans dépendre de l’ordre des
        * │   clés d’objets ; les tableaux, valeurs, ressources et révisions restent exacts.
        * │ - Les expressions dynamiques hors `requestId`, appels supplémentaires,
        * │   divergences, troncatures et wrappers exécutés restent refusés.
        * │ - CAB/CABU, les composants, plugins, commandes et cadrages partagent 2.1.66.

        * │ ## 2.1.65 - 2026-11-02

        * │ **Corrélation de request_validation Code Mode en cours**

        * │ - Le contrôleur peut corréler un appel MCP `request_validation` exact déjà
        * │   observé dans un wrapper `execute` natif encore `running`, sans attendre la fin
        * │   du tour qui dépend de la réponse du broker.
        * │ - Le garde exige un appel unique non tronqué, non exécuté et identités exactes ;
        * │   l’admission ne crée ni décision, ni permission, ni `once`.
        * │ - Un accès restauré `HELD` sur une ressource disjointe ne bloque plus cette
        * │   admission ; les recouvrements restent soumis à l’acquisition atomique.
        * │ - CAB/CABU, composants, plugins, commandes et cadrages partagent 2.1.65.

        * │ ## 2.1.64 - 2026-11-02

        * │ **Réconciliation des fins natives depuis le journal durable**

        * │ - La reprise lit le journal OpenCode V2 fini et exige son watermark `log.synced`.
        * │ - Un succès terminal unique exactement corrélé clôt l’opération sans rejouer
        * │   `once` ; une erreur ambiguë, une absence ou une divergence reste `UNKNOWN`
        * │   avec accès protégé. Aucune réponse `permission.replied` n’est déduite.
        * │ - Des accès complets compatibles et non recouvrants du même RUN peuvent
        * │   coexister ; les conflits continuent d’attendre atomiquement.
        * │ - CAB, CABU, les composants, commandes, spécifications et documents partagent
        * │   la version 2.1.64.

        * │ ## 2.1.63 - 2026-11-02

        * │ **Reprise sûre des permissions natives après redémarrage**

        * │ - Les décisions terminales d’opération sont persistées avant la réponse native
        * │   et restaurées uniquement depuis une demande et une approbation natives
        * │   terminées, avec identités et empreintes concordantes.
        * │ - Le même `once` peut continuer uniquement lorsque deux observations confirment
        * │   la permissionId et le callID exacts encore pendants, l’outil running non
        * │   exécuté et les révisions valides. Aucun nouvel envoi n’est tenté si la
        * │   permission a disparu, si once est acquitté ou si l’état est inconnu.
        * │ - La preuve de reprise est conservée dans le GET scoped par RUN. Une frontière
        * │   inconnue garde ses ressources protégées ; les RUN indépendants sans
        * │   recouvrement continuent.
        * │ - La version commune CAB/CABU, des quatre briques, commandes et documents passe
        * │   à 2.1.63.

        * │ ## 2.1.62 - 2026-11-02

        * │ **Projection sûre des opérations natives par RUN**

        * │ - Ajout d’un GET scoped par RUN pour relire l’état durable des opérations et
        * │   l’accusé `onceAcknowledged` sans exposer les jetons d’accès ou le contenu natif.
        * │ - La valeur `onceAcknowledged=false` n’est pas une preuve d’absence d’effet ;
        * │   la procédure conserve la protection jusqu’à la frontière native vérifiée.
        * │ - La version commune CAB/CABU et des quatre briques passe à 2.1.62.

        * │ ## 2.1.61 - 2026-11-02

        * │ **Réponses de permissions natives scoped par location**

        * │ - Les réponses natives `once`, `always` et `reject` utilisent maintenant la
        * │   location de la session ciblée, même lorsqu’elle diffère de la location par
        * │   défaut du client CAB.
        * │ - La version commune CAB/CABU et des quatre briques passe à 2.1.61.

        * │ ## 2.1.60 - 2026-11-05

        * │ **Instructions MCP persistantes pour le routage Code Mode**

        * │ - Le broker transmet au handshake MCP et aux descriptions d'outils une consigne OpenCode Code Mode : utiliser `execute` et le nom exact découvert par `search`.
        * │ - Aucun appel direct, shell de repli, décision ou permission supplémentaire n'est demandé ; les autres clients MCP gardent leur contrat.
        * │ - CAB/CABU et les quatre briques partagent la version 2.1.60.

        * │ ## 2.1.59 - 2026-11-05

        * │ **Routage explicite des méthodes MCP par Code Mode**

        * │ - `nativeCodingMandate` distingue les outils natifs write/edit/shell des méthodes MCP CAB, appelées via l’hôte Code Mode `execute` et le nom exact découvert.
        * │ - Sans discovery complète ou sans wrapper `execute`, le mandat reste bloqué ; aucun appel MCP direct, shell de repli, décision ou permission supplémentaire.
        * │ - CAB/CABU et les quatre briques partagent la version 2.1.59.

        * │ ## 2.1.58 - 2026-11-05

        * │ **Corrélation des CodeMode bruts terminés**

        * │ - Le contrôleur corrèle aussi un `request_validation` CodeMode dynamique non normalisé lorsque son transcript natif complet atteste l'appel terminé et son identité exacte.
        * │ - La voie reste bornée à un appel final unique, éventuellement précédé d'une recherche achevée ; troncature, appel supplémentaire et divergence restent refusés.
        * │ - La documentation précise que `execute` est l'hôte Code Mode des méthodes MCP découvertes et ne constitue pas un contournement des permissions.
        * │ - Aucune décision, permission ou `once` n'est créé ; CAB/CABU et les composants partagent la version 2.1.58.

        * │ ## 2.1.57 - 2026-11-05

        * │ **Fixture natif de recovery CodeMode conforme au prévol**

        * │ - Le scénario natif découvre désormais la signature `request_validation` avant `prepare`, conformément aux gardes CAB existantes.
        * │ - Aucun comportement produit, décision ou permission ne change ; CAB/CABU et les composants partagent la version 2.1.57.

        * │ ## 2.1.56 - 2026-11-05

        * │ **Corrélation des erreurs MCP CodeMode brutes**

        * │ - Le contrôleur reconnaît la preuve native complète d'un `request_validation` en erreur même lorsque le wrapper dynamique n'a pas pu être normalisé.
        * │ - Un seul appel exact, éventuellement précédé d'une recherche terminée, est admis ; les autres appels, identités divergentes ou métadonnées incomplètes restent refusés.
        * │ - Les gardes de décision, permission/once et les états terminaux restent inchangés ; CAB/CABU et les composants partagent la version 2.1.56.

        * │ ## 2.1.55 - 2026-11-05

        * │ **Clôture de la corrélation CodeMode native**

        * │ - Archive le correctif de corrélation de `request_validation` CodeMode en erreur après validation positive/négative, sans décision ou permission implicite.
        * │ - Conserve le terminal `NOT_ADMITTED` de l'ancienne requête ; une reprise métier demande une identité neuve.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.55.

        * │ ## 2.1.54 - 2026-11-05

        * │ **Corrélation stricte du request_validation CodeMode en erreur**

        * │ - Le contrôleur corrèle une notification uniquement lorsque le CodeMode natif prouve l'appel exact `request_validation` en erreur après admission ; aucun marqueur libre ne vaut preuve.
        * │ - Les décisions, permissions/once, requêtes terminales et gardes d'identité restent inchangées ; les tests couvrent aussi les identités divergentes et appels supplémentaires.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.54.

        * │ ## 2.1.53 - 2026-11-05

        * │ **Clôture de la restitution NO_EFFECT native**

        * │ - Archive le correctif générique du ledger d’accès après la restitution C12 confirmée, sans replay ni effet métier nouveau.
        * │ - Ajoute le delta OpenSpec et le rapport statistique à six sections ; les RUN restent hors des changements SCM.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.53.

        * │ ## 2.1.52 - 2026-11-05

        * │ **NO_EFFECT après échec natif d’édition**

        * │ - Le ledger conserve séparément fin technique et issue native, et relit les opérations héritées sans issue avant restitution.
        * │ - NO_EFFECT exige un edit natif en erreur corrélé et des révisions inchangées ; les écritures réussies, commandes échouées et preuves inconnues restent bloquantes.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.52.

        * │ ## 2.1.51 - 2026-11-05

        * │ **Clôture du fallback filesystem OpenCode V2**

        * │ - Archive le change `read-only-opencode-fs-fallback` après preuve de lecture et de listing natifs liés au RUN.
        * │ - Réconcilie les deux capacités OpenSpec et ajoute le rapport statistique d’archive à six sections.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.51.

        * │ ## 2.1.50 - 2026-11-05

        * │ **Normalisation des entrées de répertoire OpenCode**

        * │ - Le listing retire le séparateur final des entrées de type répertoire avant validation, sans transformer les chemins fichiers ni élargir la location.
        * │ - Le test natif couvre les MIME texte, l’entrée racine, les chemins absolus internes/externes et les séparateurs finaux.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.50.

        * │ ## 2.1.49 - 2026-11-05

        * │ **Filtrage des chemins de listing hors location**

        * │ - Le listing ignore les entrées représentant la racine et filtre les chemins parent/externes ; seuls les chemins relatifs restés dans la location sont restitués.
        * │ - Les tests couvrent la racine, un chemin absolu interne, une réponse MIME textuelle et un chemin externe filtré.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.49.

        * │ ## 2.1.48 - 2026-11-05

        * │ **Compatibilité des réponses filesystem OpenCode**

        * │ - La lecture native accepte les types MIME textuels et structurés servis par OpenCode ; les réponses binaires non textuelles restent refusées.
        * │ - Le listing normalise les chemins sous la location exacte, ignore l’entrée racine et refuse toujours les chemins sortants.
        * │ - Les diagnostics CLI restituent les seuls codes OpenCode contrôlés ; les gardes de RUN/session et les bornes restent inchangées.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.48.

        * │ ## 2.1.47 - 2026-11-05

        * │ **Stabilisation du helper de lecture source**

        * │ - Le helper distribué démarre correctement via son lien stable, et les échecs
        * │   du contrôleur restituent une cause filtrée plutôt qu’une erreur vide.
        * │ - La lecture source reste liée au RUN/session OpenCode, read-only et bornée ;
        * │   aucun fallback shell/execute n’est ajouté.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.47.

        * │ ## 2.1.46 - 2026-11-05

        * │ **Accès source read-only via OpenCode V2**

        * │ - Le contrôleur expose la lecture, la liste et la recherche de chemins via les routes filesystem OpenCode V2, bornées au RUN, à sa session et à sa location.
        * │ - Les chemins absolus, traversées, sources exclues, sessions occupées/divergentes et réponses excessives sont refusés ; aucune permission, commande ou écriture n’est créée.
        * │ - Le helper source-read local restitue un snapshot vérifiable ; les outils natifs absents ne sont pas remplacés par shell/execute dans la session de codage.
        * │ - CAB/CABU, les quatre briques et les commandes passent à 2.1.46.

        * │ ## 2.1.45 - 2026-11-05

        * │ **Refus d’admission terminal sans décision**

        * │ - Un HTTP 400/409 déterministe du contrôleur ferme l’approval en `NOT_ADMITTED`, distinct de `REJECTED` et sans `decision_id`, accès ou permission.
        * │ - Les anciens approvals `PENDING` avec diagnostic filtré sont clôturés au prochain poll/GET ou à la réconciliation périodique ; leur diagnostic et l’historique restent conservés.
        * │ - Les timeouts, 5xx et diagnostics inconnus restent `PENDING` selon les retries bornés existants. Aucun retry ou nouvel identifiant n’est créé automatiquement.
        * │ - CAB/CABU, broker, contrôleur, superviseur, Web et commandes passent à 2.1.45.

        * │ ## 2.1.44 - 2026-11-05

        * │ **Réconciliation des reçus CABU dépassés par le source**

        * │ - Un reçu historique `RESTARTING` peut être clos `SUPERSEDED` seulement si la récupération MCP autorisée est déjà vérifiée, les artefacts non broker correspondent encore au reçu, et les trois fichiers broker installés sont identiques au paquet CAB plus récent.
        * │ - Le garde vérifie les versions actives des services et du broker. La transition ajoutée conserve empreintes et erreurs historiques. Toute divergence conserve le reçu non terminal ; aucun reload déjà vérifié n’est rejoué et aucune nouvelle installation ne démarre dans cette invocation.
        * │ - Tests positifs et négatifs isolés, documentation OpenSpec et protocole de reprise mis à jour.
        * │ - CAB/CABU, les quatre briques et les commandes passent à 2.1.44.

        * │ ## 2.1.43 - 2026-11-05

        * │ **Récupération autorisée d’un reçu MCP failed**

        * │ - `--recover-mcp` peut désormais traiter un broker `failed` seulement sur un
        * │   reçu non terminal exact déjà autorisé, après snapshot inactive sans permission
        * │   partagée et identité native inchangée.
        * │ - L’intention précède l’unique `POST /api/location/reload` ; l’état `failed`
        * │   ordinaire, `needs_auth`, les locations occupées et les intentions existantes
        * │   restent refusés sans rejeu.
        * │ - CAB/CABU, les quatre briques et les commandes passent à 2.1.43.

        * │ ## 2.1.42 - 2026-11-05

        * │ **Preuve ledger-only après compaction native**

        * │ - Une compaction après acquisition peut utiliser le registre durable seulement
        * │   si toutes les opérations du bail sont terminales, rejetées/annulées sans
        * │   `nativeStart`, sans accès actif ni permission ; le reçu indique le mode de
        * │   couverture.
        * │ - Toute opération native démarrée, inconnue, non terminale ou toute permission
        * │   conserve le bail HELD. Les contrôles de frontière et la preview sans jeton
        * │   restent requis.
        * │ - CAB/CABU, les quatre briques et les commandes passent à 2.1.42.

        * │ ## 2.1.41 - 2026-11-05

        * │ **Réconcilier les validations rejetées lors d’un bail de test inutilisé**

        * │ - La récupération tokenless reconnaît un rejet natif corrélé uniquement sans
        * │   permission ni accès associé ; les validations approuvées ou incertaines restent bloquantes.
        * │ - Les wrappers Code Mode sont classés sans effet seulement à partir de
        * │   métadonnées natives complètes et d’une liste fermée d’outils CAB ; méthode
        * │   inconnue, commande ou troncature conservent HELD.
        * │ - La preview GET fournit un code de blocage et les états d’opération filtrés,
        * │   sans argument, sortie native ni jeton.
        * │ - CAB/CABU, les quatre briques et les commandes passent à 2.1.41.

        * │ ## 2.1.40 - 2026-11-05

        * │ **Reprise protégée des baux de test restaurés**

        * │ - Formalise et teste le replay exact du POST acquire après redémarrage pour
        * │   récupérer le jeton du bail existant, sans créer de réservation ni autoriser
        * │   une commande ; les projections GET restent sans jeton.
        * │ - Quand le jeton et le payload original manquent, une preview filtrée puis une
        * │   restitution sans effet sont permises uniquement pour un bail restauré
        * │   inutilisé dans un job armé du même change, après preuve native complète.
        * │ - `reconciliationRequired` reste actif jusqu’à réconciliation native ou
        * │   restitution sans effet ; toute divergence, activité ou mutation conserve
        * │   HELD. CAB/CABU, les quatre briques et les commandes passent à 2.1.40.

        * │ ## 2.1.39 - 2026-11-05

        * │ **Corrélation Code Mode statique**

        * │ - Le client normalise les commandes littérales en template et une constante
        * │   chaîne strictement bornée pour `request_validation`, sans évaluer JavaScript
        * │   ni élargir les permissions ou la corrélation native.
        * │ - Les lectures GET des réservations de tests omettent les jetons bearer ;
        * │   les réponses POST autorisées et les gardes des mutations restent inchangées.
        * │ - Tests positifs/négatifs isolés et protocole de récupération documentés.
        * │ - CAB/CABU, les quatre briques et les commandes passent à la version commune
        * │   2.1.39.

        * │ ## 2.1.38 - 2026-11-01

        * │ **Réconciliation sûre d’une discovery héritée**

        * │ - `complete` reconnaît dans une recovery RUN historique non signée au plus
        * │   une discovery native `request_validation` exacte, complète, non tronquée,
        * │   horodatée et read-only, quelle que soit sa position dans le transcript.
        * │ - Les preuves d’approbation, once consommée, commande exacte exit 0 et
        * │   readiness finale restent obligatoires ; aucune demande ou permission n’est
        * │   rejouée. Les recoveries signées et les preuves dupliquées ou invalides
        * │   restent refusées.
        * │ - CAB/CABU, les quatre briques et les commandes partagent la version 2.1.38.

        * │ ## 2.1.37 - 2026-11-01

        * │ **Prévol natif borné pour la récupération**

        * │ - `prepare` exige désormais la découverte littérale et scellée de `request_validation` avant le gel, ainsi que `shell: ask` et `edit: ask` sur la candidate.
        * │ - Toute discovery après le gel est refusée avant admission ; les attentes MCP utilisent un délai fini et conservent le même identifiant d’approbation pour les polls.
        * │ - CAB et CABU ainsi que les quatre briques et commandes partagent la version 2.1.37.

        * │ # Changelog

        * │ ## 2.1.36 - 2026-11-01

        * │ **Réconciliation des fins natives après SSE terminal**

        * │ - Après un événement SSE terminal sans partie d’outil exploitable, le
        * │   contrôleur relit le transcript natif uniquement pour les opérations non
        * │   résolues de la session concernée et applique les mêmes gardes de preuve.
        * │ - Une commande terminée avec exit non nul clôt l’opération technique, sans
        * │   satisfaire un prévol exigeant exit 0 ni rejouer une permission.
        * │ - CAB/CABU et les briques communes sont alignées en 2.1.36.

        * │ ## 2.1.35 - 2026-10-31

        * │ **Retrait des jetons d’accès libérés**

        * │ - Les accès libérés par `locks/release` ou publication ne conservent plus le
        * │   jeton brut ; le rejeu exact reste vérifié par l’empreinte de la requête.
        * │ - Les réponses de libération et les lectures de registre ne retournent plus
        * │   de jeton pour un accès `RELEASED`.
        * │ - CAB/CABU et les briques communes sont alignées en 2.1.35.

        * │ ## 2.1.34 - 2026-10-31

        * │ **Identité minimale du bootstrap moniteur**

        * │ - `/CAB start` vérifie version et workspace par `GET /api/identity` sans lire
        * │   le snapshot multi-RUN destiné au tableau de bord.
        * │ - L’endpoint d’identité est en lecture seule, local et ne retourne aucun RUN,
        * │   change, session ou événement. `/api/snapshot` et SSE conservent leur contrat.
        * │ - CAB/CABU et les briques communes sont alignées en 2.1.34.

        * │ ## 2.1.33 - 2026-10-31

        * │ **Retrait de l’alias minuscule `/cab`**

        * │ - `/CAB` devient l’unique commande canonique de pilotage ; le fichier `cab.md`
        * │   et les invocations `/cab` sont retirés des commandes actives et distribuées.
        * │ - `/CAB update` synchronise atomiquement `CAB.md` et `CABU.md`, retire l’ancien
        * │   fichier global `cab.md` et restaure le jeu précédent en cas d’échec.
        * │ - Les références actives, tests de distribution et briques CAB/CABU sont
        * │   alignés sur la version commune 2.1.33 ; les mentions historiques restent intactes.

        * │ ## 2.1.32 - 2026-10-31

        * │ **Réattachement sûr du plugin de contexte**

        * │ - Après redémarrage OpenCode, le plugin peut reprendre son PID courant uniquement si l’ancien PID est prouvé mort ; ancien PID vivant ou contrôle indéterminé restent refusés.
        * │ - Les règles ciblées de session, modèle, connexion et messages sont conservées sans réécriture.

        * │ ## 2.1.31 - 2026-10-31

        * │ **Fin native avant rattachement**

        * │ - Réconciliation de la fin native prouvée avant rattachement à un accès conservé ; gardes, jeton et fencing inchangés.
        * │ - Après redémarrage, preuve native APPROVED strictement corrélée utilisable sur demande pour rattachement en vue de l’annulation ; aucune permission exécutable restaurée.
        * │ - Libération réconciliée existante : annulation et invalidation d’un diagnostic rattaché non exécuté.

        * │ ## 2.1.30 - 2026-10-30

        * │ **Distribution complète du garde de permissions**

        * │ - permission-policy ajouté au groupe déployé du moniteur par CABU.
        * │ - Vérification des imports relatifs par source et destination réelle avant coupure ; un autre groupe ne masque plus une dépendance manquante.
        * │ - Import du client réellement installé et refus de paquet incomplet qualifiés ; politique de permissions inchangée.

        * │ ## 2.1.29 - 2026-10-30

        * │ **Permissions avant prévol**

        * │ - Origine des gels de revue distinguée de CABU ; contrôle structuré requiredNativeAsk avant prompt/MCP et inspection filtrée de politique.
        * │ - Prédicat client/contrôleur partagé sans changement de résolution ; refus deny/allow/contexte préservés.
        * │ - Sortie de revue minimale explicite par le propriétaire, preuve avant/après et autres deny conservés ; aucun rétablissement automatique.

        * │ ## 2.1.28 - 2026-10-30

        * │ **Pending MCP et récupération CABU**

        * │ - Attente bornée des transitions MCP sans répétition de connect/disconnect ; intention native durable.
        * │ - Reçu MCP_RECOVERY_REQUIRED et reprise vérifiée du même journal, sans boucle de repli ou nouvelle installation implicite.
        * │ - Récupération globale explicitement liée au reçu, intention unique non rejouable et contrôles PID/sessions/frontière ; OpenCode, demandes, once et modèles préservés.

        * │ ## 2.1.27 - 2026-10-30

        * │ **Rangement immédiat et couleurs du moniteur**

        * │ - Vue confirmée appliquée dès la réponse archive/delete/restore, même en mode Manuel ; les anciennes lectures ne réaffichent plus les lignes.
        * │ - BLOCKED bleu, DONE vert, STOPPED orange ; sélection, état textuel et WAITING jaune conservés.
        * │ - Aucun assouplissement de l’éligibilité ni rangement de sources OpenSpec réelles.

        * │ ## 2.1.26 - 2026-10-30

        * │ **Remédiation des incidents natifs et du moniteur**

        * │ - Projection GET compacte du registre pour le moniteur, sans relever le plafond de collecte ; causes HTTP/taille/format/délai explicites.
        * │ - Helpers explicites de préparation native et diagnostic corrélé des erreurs fournisseur/découverte seule/entrées divergentes, sans retry ou permission.
        * │ - Procédure de réconciliation, conservation du choix LLM et revue complète des conducteurs ; les gardes exactes et preuves de tests restent requises.

        * │ ## 2.1.25 - 2026-10-30

        * │ **Porte-mandat Bash exact**

        * │ - Payload Bash revu et scellé dans le contrôleur, invocation courte liée au SHA256 : le modèle ne recopie plus le corps long.
        * │ - Décision, révisions, accès exclusif et once natifs conservés ; longueur/hash/CWD/UTF-8 vérifiés avant payload, sans fichier mutable ni retry.
        * │ - Stages privés immuables, idempotence limitée aux métadonnées et refus après restauration/fin ou contexte divergent ; anciens mandats inchangés.

        * │ ## 2.1.24 - 2026-10-30

        * │ **Admission observée et refus de transition**

        * │ - Instantané BUSY/STABLE du RUN et lecture ciblée de propriétaire/validation/décision locale pour une demande.
        * │ - Refus409 précoce et400 tardif enrichis sans changer leurs gardes, statut, unicité ou absence d’effet ; aucune attente/reprise automatique côté serveur.
        * │ - STABLE reste une observation, sans réservation ni autorisation ; les pilotes conservent les identités et relisent la décision avant poursuite explicite.

        * │ ## 2.1.23 - 2026-10-30

        * │ **Readiness vide en Code Mode**

        * │ - Reconnaissance ciblée de broker_readiness({}) lorsque l’unique métadonnée native achevée omet input ; aucun défaut générique d’arguments ajouté.
        * │ - Métadonnées et empreinte brute conservées ; formes voisines, erreurs, autres outils et appels ajoutés restent bloquants, sans autorité de décision/permission nouvelle.

        * │ ## 2.1.22 - 2026-10-30

        * │ **Arguments d’écriture vérifiés avant once**

        * │ - tool_input_sha256 lie les arguments write/edit approuvés à la demande, au retry et à la décision corrélée.
        * │ - Le client dérive la preuve de la partie native ; une entrée divergente ou non prouvée invalide le mandat protégé avant once, avec diagnostic filtré et fichier conservé.
        * │ - Les anciens mandats restent compatibles sans protection nouvelle revendiquée ; le protocole exige l’empreinte pour les prochains write/edit et conserve la vérification après effet.

        * │ ## 2.1.21 - 2026-10-30

        * │ **Projection portable du contexte**

        * │ - Hook natif ciblé à chaud pour écarter les anciens raisonnements et métadonnées fournisseur de la seule requête après transition PLLM/compte, sans changer modèle, SID, PID ou histoire enregistrée.
        * │ - Connexion opaque vérifiée à chaque génération, portée fermée par messages/session, réponses nouvelles et sessions étrangères conservées.
        * │ - Procédure de continuité historique avant reprise, mode2 conservé, qualification synthétique et application réelle séparées.

        * │ ## 2.1.20 - 2026-10-30

        * │ **Lanceur et preuve de continuité**

        * │ - Helper fournisseur exécutable par son lien installé ; chemins canonique/lié vérifiés avec canal secret privé et effet unique.
        * │ - Adoption du modèle explicitement distincte de la continuité historique : nouveaux marqueurs de réponse et contrôle du SID historique avant reprise.
        * │ - Cas Responses inter-comptes reproduit sur2.2.0 ; limite de reprise au même modèle documentée, sans effacement, nouveau SID ou réparation native prétendue.

        * │ ## 2.1.19 - 2026-10-30

        * │ **Fournisseur et modèle à chaud**

        * │ - Transition explicite du choix dans le même job/session avec historique, préparation, prévol natif et reprise sans rejeu ; choix explicite libre de l’ancienne politique, PLLM par défaut.
        * │ - Raccord fournisseur V2 par canal secret privé, verrou/reçu non secret et confirmation de connexion ; comportement qualifié sur OpenCode2.2.0 sans reload/dispose ni interruption des pairs.
        * │ - SCM réussi suivi de CABU et notification de l’activation ; clés et choix des jobs restent des opérations corrélées des propriétaires.

        * │ ## 2.1.18 - 2026-10-30

        * │ **Entrées modèle explicites**

        * │ - Refus de model.variant avant tout HTTP dans les créations, sondes, prompts et changements de modèle ; erreur fixe indiquant model.reasoning, sans repli silencieux vers default.
        * │ - Lecture native conservée, conversion explicite documentée ; reasoning valide et omission intentionnelle du niveau restent compatibles. Aucun modèle actif modifié par ce correctif source.

        * │ ## 2.1.17 - 2026-10-30

        * │ **Coordination des incidents de codage CAB**

        * │ - Signalement au chat « Correctif CAB - OC », réutilisé ou créé si absent ; suivi corrélé jusqu’au correctif qualifié et à son activation CABU vérifiée.
        * │ - Procédure unique distribuée dans le plugin, le skill et la commande ; retour aux sessions concernées avec preuves, sans transfert de mandat ni rejeu de permission.

        * │ ## 2.1.16 - 2026-10-30

        * │ **Motifs des refus de décision HTTP**

        * │ - Les400 vides des décisions deviennent JSON filtrés : code précis, message français fixe et indicateur local decision_recorded.
        * │ - Causes de révision/admission conservées avant et après contrôle natif ; gardes,409 et201 de succès inchangés, aucune décision/once implicite.

        * │ ## 2.1.15 - 2026-10-30

        * │ **Démarrage CABU et récupération durable**

        * │ - Build corrigé : GET /status de maintenance borné16Mio, erreur de taille explicite, autres limites inchangées ; reprise du journal avant nouvelle installation.

        * │ - Attente de la version contrôleur dans le budget configuré, au démarrage et au rollback ; diagnostic de démarrage conservé.
        * │ - Une reprise de rollback échouée reste non terminale et conserve son journal ; les données métier et permissions ne sont jamais rejouées.

        * │ ## 2.1.14 - 2026-10-30

        * │ **Isolation de la location MCP et des sondes**

        * │ - Découverte serveur sans scope implicite, contrôles MCP à cible vérifiée et refus des arguments divergents ; appelants internes clarifiés.
        * │ - Sonde jetable au workspace partagé avec deny global et modèle explicite ; aucune reconnexion automatique. Documentation et exemples courants génériques ; activation distincte après qualification.

        * │ ## 2.1.13 - 2026-10-29

        * │ **Restitution des réservations sans effet**

        * │ - Route release-unused explicite avec autorisation humaine, attestation exhaustive, relecture native et reçu durable ; aucun nettoyage fictif ni libération sur timeout.
        * │ - Gardes de génération, quiescence, restauration et parcours ordinaire conservés ; documentation et jeu commun 2.1.13. Activation distincte.

        * │ ## 2.1.12 - 2026-10-29

        * │ **Diagnostics de notification et refus avant admission**

        * │ - Dernier diagnostic HTTP/code reconnu conservé et exposé par le broker sous la lease de notification exacte ; champs distants arbitraires exclus, anciennes approbations compatibles.
        * │ - Refus locaux de validation comptés une fois par tentative dans le RUN connu, sans admission, décision ou permission implicite. Distribution2.1.12 et consignes alignées.

        * │ ## 2.1.11 - 2026-10-29

        * │ **Erreurs MCP directes et historiques volumineux**

        * │ - Provenance native directe qualifiée pour le retry historique access_id vide, sans retrait des gardes, altération du transcript ou rejeu once.
        * │ - Pagination adaptative sous le plafond inchangé de 2 Mio, sans résultat partiel ; un message unique trop volumineux reste refusé. Consignes CAB et version commune alignées ; activation distincte.

        * │ ## 2.1.10 - 2026-10-29

        * │ **Édition native, récupération et protocole V2**

        * │ - Qualification isolée de `edit` natif OpenCode 2.2 : signature, remplacement partiel sous CAB ask/once, refus et ambiguïté sans écriture. Consignes V2 dans le skill et la commande CAB ; distinction avec la découverte MCP.
        * │ - Un RUN sans mandat attend l’orchestrateur sans prompt automatique du superviseur. Les gardes existantes restent prioritaires ; aucune activation réelle ne découle de cette préparation source.

        * │ - Récupération bornée d’un refus MCP V2 avant enregistrement ; schéma access_id non vide, permissions isolées par session sans assouplir les contrôles globaux.
        * │ - Métriques natives tokens/coût validées et événements SSE data/location reconnus ; aucune mesure historique reconstruite.
        * │ - Priorité de raisonnement medium puis high sur le même modèle, documentée aux nouvelles sessions et reprises avec prévol et réconciliation ; aucun changement des sessions actives par la préparation source.

        * │ ## 2.1.9 - 2026-10-29

        * │ **Acquittement littéral de découverte Code Mode**

        * │ - Reconnaître un unique search suivi du retour d’une chaîne littérale, avec liste native concordante et non tronquée.
        * │ - Conserver une projection diagnostique sans autorité et tous les contrôles MCP/ask/once ; qualifier la forme sur OpenCode 2.2 puis aligner la distribution en 2.1.9.

        * │ ## 2.1.8 - 2026-10-29

        * │ **Preuves natives Code Mode OpenCode 2.2**

        * │ - Corréler les enveloppes execute strictes avec leurs appels MCP et leur provenance native, en refusant programmes ambigus, résultats transformés et sorties tronquées.
        * │ - Vérifier les permissions shell et les écritures relatives depuis leurs appels sources ; conserver once, cible, dates et fin native sans utiliser executed comme preuve autonome.
        * │ - Qualifier le prévol et une écriture sur OpenCode 2.2 réel isolé, conserver les frontières des recoveries et aligner la distribution commune en 2.1.8.

        * │ ## 2.1.7 - 2026-10-29

        * │ **Réconciliation explicite des prévols rejetés**

        * │ - Ajouter reconcile-rejected sous autorité humaine, avec empreinte native et exclusion de tout effet, sans reconstruction de décision exécutable.
        * │ - Lier la confirmation et la levée du gel global au reçu du recovery et à la quiescence de la cohorte.
        * │ - Conserver les refus du retry ordinaire et exiger un nouveau prévol avec décision et once propres ; aligner la distribution commune en 2.1.7.

        * │ ## 2.1.6 - 2026-10-28

        * │ **Fermeture de CAB avec le serveur OpenCode**

        * │ - Calculer le sceau de maintenance depuis un instant unique pour éviter un refus artificiel à 60 001 ms, sans relâcher la limite de 60 000 ms.
        * │ - Arrêter les trois services et le gardien de verrou après disparition prouvée du serveur OpenCode suivi, avec nettoyage borné et sans boucle systemd.
        * │ - Distinguer fermeture du serveur, fermeture d’un client et panne HTTP/SSE ; permettre l’attente avant premier rattachement.
        * │ - Conserver RUN, jobs, réservations, décisions et gels sans purge, clôture métier ou rejeu de permission.
        * │ - Qualifier EOF MCP avec demande en attente ; aligner la distribution et les attentes de cible en 2.1.6 en conservant les preuves historiques 2.1.5. Aucune installation ni activation par cette préparation source.

        * │ ## Unreleased - date à définir

        * │ **Qualification historique 1.7.1 vers 2.1.5**

        * │ - Aligner le contrat de transition mixte et le banc de maintenance sur 2.1.5.
        * │ - Distinguer l’annonce publique reconnue du protocole de test de l’état métier protégé par l’empreinte, en conservant le refus des valeurs inconnues.
        * │ - Restaurer le paquet historique épinglé depuis Git et qualifier les essais uniquement dans des fixtures locales.

        * │ ## 2.1.5 - 2026-10-28

        * │ **Pagination et preuve native OpenCode**

        * │ - Ne plus combiner order et cursor sur les pages suivantes des sessions et messages V2 ; conserver les bornes et refus de pagination.
        * │ - Vérifier le prévol V2 d’un échange unique à partir du modèle/variante observés sur l’assistant lorsque le parent les omet, sans fabriquer de métadonnées ni accepter un parent partiel ou contradictoire.
        * │ - Conserver les preuves héritées et les jobs existants, et aligner la distribution 2.1.5.

        * │ ## Unreleased - date à définir

        * │ **Codes historiques du moniteur**

        * │ - Reconnaître exactement L1 et L2 depuis le premier titre admissible, sans renumérotation et sans élargir les autres formats à un seul chiffre.
        * │ - Couvrir les formats existants, les refus et la lecture de changes actifs et archivés référencés.

        * │ ## 2.1.4 - 2026-10-28

        * │ **Compatibilité des catalogues PLLM**

        * │ - Accepter les couples stricts schéma 2 / six politiques et schéma 3 / sept politiques ; conserver les gardes de priorité, sélection et dates, ainsi que le raisonnement et le prévol natif.
        * │ - Permettre la sélection, la preuve et la conservation de mode7 sans modifier les jobs existants ou réécrire le catalogue.
        * │ - Aligner la distribution 2.1.4 et documenter le raccord au catalogue public actif.

        * │ ## 2.1.3 - 2026-10-28

        * │ **Credential de mise à jour et installation mixte**

        * │ - Prévol du credential systemd avant coupure et raccord explicite `--opencode-password-env-file` à la seule variable OPENCODE_PASSWORD de project.env ; aucune obligation pour les projets sans OpenCode, aucun secret dans les reçus et aucun écrasement de credential différent.
        * │ - Politique cab-source compatible avec les releases gérées des services/Web ; les trois modules broker src/ restent ordinaires et les anciens liens restent restaurables.
        * │ - Diagnostics systemd filtrés par composant conservés après repli et rapportés par le CLI, notamment 243/CREDENTIALS.
        * │ - Base distribuée 2.1.3 et cachebusters renouvelés ; tests source et raccord OpenCode distincts d’une activation réelle du patch.

        * │ ## 2.1.2 - 2026-10-28

        * │ **Codes de lot dans le moniteur**

        * │ - Colonne « codes de lot » en deuxième position des tableaux RUN et CHANGE, issue du titre du change associé, actif ou archivé référencé.
        * │ - Cellule vide sans code explicite ou document admissible ; tris, filtres, compteurs et actions conservés.
        * │ - Base commune CAB 2.1.2 et cachebusters des plugins renouvelés ; admission du broker chargé 2.1.1 conservée. Aucun déploiement actif déduit de cette qualification source.

        * │ ## 2.1.1 - 2026-10-28

        * │ **Identifiants CAB en majuscules**

        * │ - Plugin principal `CAB`, skill `$CAB`, commande `/CAB` et marketplace affichée `CAB Codex Plugins` alignés avec `CABU`, `$CABU` et `/CABU`.
        * │ - Sélecteurs d’installation et garde cab-source adaptés au plugin `CAB` ; chemins techniques et alias `/cab` conservés.
        * │ - Base commune 2.1.1 pour les quatre briques, plugins, scripts et commandes ; preuve de broker chargé 2.1.0 conservée pour la maintenance qualifiée.

        * │ ## 2.1.0 - 2026-10-28

        * │ **CABU rapide et récupération runtime**

        * │ - Plugin `CABU`, skill `$CABU` et commande `/CABU` nommés en majuscules ; chemins de distribution alignés.

        * │ - Ciblage V2 par x-opencode-directory, sans repli V1.
        * │ - Arrêt en échec du contrôleur après perte d’autorité afin que systemd restaure le registre durable.
        * │ - CABU prépare les fichiers avant coupure et réutilise les validations syntaxiques liées aux empreintes ; durées de préparation, coupure et total mesurées.
        * │ - Redémarrage systématique des trois services ; OpenCode actif exige le rechargement du broker et une preuve fraîche de sa version.
        * │ - Coupure sans notification ni modification des RUN ; conservation des décisions consommées et réconciliation des effets inconnus sans rejeu.

        * │ ## 2.0.0 - 2026-10-28

        * │ **Migration exclusive OpenCode V2**

        * │ - Passage de toutes les briques CAB à la version majeure 2.0.0.
        * │ - OpenCode V1 et toutes les versions 1.x sont refusés ; transport HTTP V2 authentifié par Basic Auth, avec credential local protégé.
        * │ - Contrôleur, superviseur, moniteur, maintenance, réparation, broker, commandes et documentation migrés vers les contrats V2.
        * │ - Les anciens champs de transcript `tools` ne sont pas exposés par le schéma V2 ; la réconciliation qui dépend de cette preuve refuse donc ce cas sans effet.

        * │ ## 1.10.11 - 2026-10-27

        * │ **plugin, skill et commande CABU**

        * │ - Ajout du plugin CABU autonome et de son skill d’entrée ; `/CABU` reste la commande distribuée séparément et délègue à `/CAB update`.
        * │ - Incrément commun des briques CAB à 1.10.11.

        * │ ## 1.10.10 - 2026-10-28

        * │ **alignement de la distribution**

        * │ - Incrément commun des versions CAB ; `/CABU` reste l’accès direct à `/CAB update`, conformément à la spécification et à l’implémentation existantes.

        * │ Toutes les évolutions significatives de CAB seront documentées dans ce fichier.

        * │ ## 1.10.9 - 2026-10-27

        * │ **mise à jour forcée par CABU**

        * │ - `/CABU` continue de déléguer à `/CAB update`, qui ne consulte plus les états
        * │   RUN ou de coordination avant l'arrêt des trois unités systemd CAB.
        * │ - L'update remplace les fichiers des quatre briques et redémarre controller,
        * │   supervisor et monitor à chaque invocation, avec sauvegardes et retour arrière.
        * │ - Les fichiers broker sont installés même sans OpenCode ; le rapport marque sa
        * │   version runtime `INDISPONIBLE` lorsqu'elle n'est pas observable.
        * │ - Plugin, broker, modules, unités, Web, commandes et package Python passent en
        * │   1.10.9.

        * │ ## 1.10.8 - 2026-10-28

        * │ **mise à jour autonome du bridge**

        * │ - `/CAB update` et `/CABU` vérifient leur association au plugin et au skill de
        * │   maintenance, suspendent les RUN réservés sous `SHARED_MAINTENANCE`, mettent à
        * │   jour les quatre briques et démarrent les trois unités systemd CAB.
        * │ - Le broker géré par OpenCode est reconnecté par les routes MCP natives, avec
        * │   contrôle de `/mcp` et de sa readiness ; OpenCode n'est pas tué ni redémarré.
        * │ - Les RUN restent en `PAUSE` ou `STOP`, les gels globaux étrangers restent
        * │   intacts et aucune unité n'est activée au login.

        * │ ## 1.10.7 - 2026-10-28

        * │ **maintenance et demande en pause**

        * │ - Preuve broker avec propriétaires de fichiers et de répertoire explicitement distincts de l'UID d'exécution ; ancienne preuve compatible, aucun changement de droits ou d'artefact par la maintenance.
        * │ - Réconciliation d'une demande du job courant sous PAUSE, même sans admission préalable, limitée au rejet après preuve native PENDING sans effet ; timeout suivi du même polling, persistance atomique et refus des approbations ou acquisitions.
        * │ - Distribution commune 1.10.7 ; migration et reprise CISMP autorisées séparément par le développeur, avec vérification des versions réellement actives.

        * │ ## 1.10.6 - 2026-10-27

        * │ **medium par défaut**

        * │ - Le contrôleur demande medium par défaut pour les nouveaux jobs automatiques.
        * │   Un niveau explicitement fourni par le prompt reste prioritaire ; les
        * │   prévols et reprises conservent exactement le niveau retenu.
        * │ - Incrément commun des briques et supports source de 1.10.5 à 1.10.6. Les
        * │   sessions existantes et services actifs ne sont pas modifiés.

        * │ ## 1.10.5 - 2026-10-27

        * │ **préparation source**

        * │ - Commande canonique `/CAB` en majuscules, avec `/cab` comme alias de compatibilité.
        * │ - Ajout de `/CABU` sans argument, équivalent exact de `/CAB update` ; procédure unique,
        * │   dépendance locale de même version et refus des arguments supplémentaires avant effet.
        * │ - Distribution du jeu CAB.md, CABU.md et cab.md : préparation complète, vérification
        * │   des versions et contenus, préservation des copies locales divergentes ou plus récentes,
        * │   restauration des seules commandes remplacées en cas d'échec.
        * │ - Briques, copies broker, modules, unités, commandes et manifeste alignés sur 1.10.5
        * │   avec cachebuster neuf. Origine 1.10.4 conservée pour la maintenance ; formats et
        * │   marqueurs de protocoles existants inchangés. Aucune activation des services utilisateur.

        * │ ## 1.10.4 - 2026-10-27

        * │ **préparation source**

        * │ - Monitor : dernière vue et cadence sur une seule ligne après l'identité du workspace, avec défilement local sur petit écran.
        * │ - Vue manuelle persistante : états observés, compteurs, sélection et détails conservés entre rafraîchissements, même après perte SSE ou erreur. Les commandes vérifient séparément la fraîcheur courante ; la carte Web garde son expiration de trente minutes.
        * │ - RUN et Changes triés par nombre de tâches cochées décroissant, puis identifiant du change alphabétique et identifiant RUN ; avancement inconnu placé après zéro, sans modifier les données sources.
        * │ - Toutes les briques, modules, copies broker, plugin, commande et supports courants alignés sur 1.10.4 avec cachebuster neuf. Origine de maintenance 1.10.3 conservée et transition qualifiée à deux UID en environnement isolé, sans installation ni activation des services utilisateur.
        * │ - Protocole corrigé dans son référentiel template puis synchronisé vers CAB : bootstrap du Monitor, catalogue des étapes et coordination par ressource réconciliés. Commande et skill conservent le choix PLLM de session et attendent une instruction sans modèle admissible ; les anciennes consignes de benchmark automatique périodique sont retirées.
        * │ - Références OpenSpec PLLM réconciliées avec cette attente humaine : anciennes échéances conservées sans réactivation automatique et sondes statistiques indépendantes. Le contrôle documentaire compare désormais les trois références courantes aux supports CAB ; archives et composants actifs inchangés.

        * │ ## 1.10.3 - 2026-10-26

        * │ **préparation source**

        * │ - Préparation vérifiée du catalogue public du skill actif et patch non secret à transmettre au contrôleur lors du démarrage autorisé ; configuration explicite et options existantes conservées, sans benchmark ni écriture automatique.
        * │ - Rapprochement contrôlé opencodego vers opencode-go : identité exacte prioritaire, unicité, connexion et modèle inchangé ; provenance logique conservée avec l'identité native, y compris pour les preuves d'indisponibilité.
        * │ - Prévol et indisponibilité compatibles avec parent.info.model.variant et parent.info.variant ; refus des contradictions entre champs parent et assistant, des preuves manquantes et des réponses incomplètes.
        * │ - Incrément commun des briques et paquet reproductible ; transition depuis 1.10.2 qualifiée séparément en banc isolé. Publication et activation restent distinctes. Les anciens contrats restent lisibles ; un ancien lecteur strict ne prend pas en charge le nouveau champ logicalProviderID après nouvel armement.

        * │ ## 1.10.2 - 2026-10-26

        * │ **préparation source**

        * │ - La session de pilotage peut fournir providerMaxBytes à /model-policy/resolve et dans modelSelection à l'armement : budget entier positif en octets appliqué au seul /provider de l'appel, sans plafond fixe ajouté. Omission compatible à 2 Mio, autres observations et catalogue PLLM inchangés.
        * │ - Dépassements et valeurs invalides refusés sans corps privé ; budget local, sans changement des modèles ou jobs existants. Incrément commun des briques et compatibilité de maintenance depuis 1.10.1 conservée.

        * │ ## 1.10.1 - 2026-10-26

        * │ **préparation source**

        * │ - Preuve du broker : reconnaître un enfant créé depuis tout thread du même OpenCode, avec déduplication, contrôle d’identité parent après découverte et gardes UID/commande/parent/unicité conservées. Une disparition de thread concurrente est tolérée ; les autres erreurs restent bloquantes.

        * │ - Conserver les clés logiques historiques à la restauration sans donner de nouvelle réservation de test non canonique. Réparation ciblée du candidat sous le même HELD après échec de restauration : reçu et stages initiaux préservés, reprise idempotente, nouvelle release immuable et aucune réécriture du registre métier.

        * │ - Maintenance ordinaire : porter à 16 Mio les seules lectures du registre GET /runs et controller-runs.json, sans troncature ni purge ; conserver 2 Mio sur les autres réponses et 4 Mio sur les autres fichiers.
        * │ - Tester les refus des bornes et qualifier succès/récupération avec un grand registre et deux UID réels, sans assouplir PAUSE, HELD, propriétés ou identités.
        * │ - Aligner les briques, commande, plugin et supports courants sur 1.10.1 ; conserver 1.10.0 parmi les versions broker chargées qualifiées. Installation locale et reprise CISMP restent distinctes de la préparation source, sans action Git implicite.

        * │ ## 1.10.0 - 2026-10-25

        * │ **préparation source**

        * │ - Correctif de maintenance : admettre la version broker chargée 1.9.0 dans reuse-readonly vers 1.10.0, en conservant la liste fermée et tous les contrôles de preuve ; qualifier succès et récupération avec deux UID réels.

        * │ - Modèle de codage : modèle explicite du prompt prioritaire, sinon PLLM automatique ; raisonnement high par défaut, puis xhigh, puis politique de priorité inférieure. Un modèle explicitement imposé incompatible bloque. Catalogue public configurable, prévol natif exact, choix persisté et transmis lors des reprises ; contrats historiques conservés sans adoption implicite. Aucun benchmark fournisseur ou changement d'agent actif par la préparation source.

        * │ - Même verrouillage étendu aux navigateurs externes DEVOPS, notamment Chromium et Firefox : fermeture des sessions/processus de test et restitution vérifiée des profils et ports avant libération, sans toucher aux sessions utilisateur préexistantes.

        * │ - Réservations durables Docker/LXC par RUN/change, acquisition atomique et attente FIFO par environnement ; les verrous de commandes restent temporaires. Libération après fins natives, nettoyage puis vérification corrélés et réussis, avec reçus idempotents et reprise sans expiration automatique.
        * │ - Publication, changement de génération et clôture refusés tant qu'un environnement reste réservé ; les pairs indépendants continuent. Le registre 4 enrichi après premier usage est refusé par les anciens lecteurs stricts.
        * │ - Moniteur : liste Manuel, 1s, 3s, 7s, 30s, 1m, 5m, 10m, 30m, choix mémorisé et bouton Actualiser. Le SSE respecte la cadence de la vue et la collecte serveur reste partagée.
        * │ - Carte Web Disponible pendant les 30 minutes suivant un rafraîchissement réussi, puis Non observé. Une perte SSE ou un rafraîchissement échoué ne remet pas ce délai à zéro.
        * │ - Incrément mineur source 1.9.0 vers 1.10.0, sans déploiement, migration runtime ni changement d'infrastructure.

        * │ ## 1.9.0 - 2026-10-25

        * │ **préparation source**

        * │ - Politique explicite reuse-readonly : preuve des trois artefacts broker
        * │   existants, aucune installation ou écriture intercomptes de maintenance,
        * │   versions sur disque et réellement chargées distinguées.
        * │ - Intention durable avant déconnexion ; gel et récupération après panne ou
        * │   réponse ambiguë, sans faux rollback vers un processus ancien disparu.
        * │ - Qualification isolée de deux UID réels et régressions des modes existants.
        * │ - Incrément mineur demandé de 1.8.0 vers 1.9.0 pour les sources, distribution
        * │   et supports ; aucune installation, relance réelle, mutation du projet piloté ou Git.

        * │ ## 1.8.0 - 2026-10-27

        * │ **préparation source**

        * │ - Admission des validations après vérification native ask ; propriétaire et
        * │   opération persistés ensemble avant traitement de décision.
        * │ - Réconciliation explicite d'un prévol orphelin PENDING prouvé sans effet,
        * │   avec reçu durable REJECTION_ONLY : seul le rejet est permis, jamais once.
        * │ - Profil frozen-recovery-controller avec journal privé BOOTSTRAP_HELD,
        * │   chargement du contrôleur puis adoption native du véritable HELD ; maintien
        * │   du RUN/job/candidate et des frontières, sans assouplir retry ou complete.
        * │ - Transition bornée contrôleur 1.8.0 / broker, superviseur et Web 1.7.1
        * │   explicitement qualifiée ; versions du paquet et des processus séparées.
        * │   OpenCode et broker restent ouverts. Le rollback peut rester gelé ; aucun
        * │   retour à un lecteur incompatible après reçu REJECTION_ONLY.
        * │ - Jeu source et distribution alignés sur 1.8.0, documentation concurrente
        * │   réconciliée. Aucun déploiement, réparation de récupération vivante ou effet Git effectué.
        * │ - Mode explicite managed-release : liens relatifs vérifiés, nouvelles releases
        * │   immuables, bascule des pointeurs et retour arrière conservant les anciennes
        * │   releases ; alignement ordinaire distinct après la récupération mixte.
        * │ - Diagnostic approval-metadata par GET depuis une observation native existante,
        * │   sans lecture du magasin privé ni annulation. Une attribution absente reste
        * │   inconnue et une observation historique ne vaut pas preuve actuelle.

        * │ ## 1.7.1 - 2026-10-20

        * │ **préparation source**

        * │ - /cab update déploie broker, contrôleur, superviseur et Web, y compris actifs,
        * │   avec préparation complète, sauvegardes et gel durable de maintenance.
        * │ - Attente d'une frontière sûre, conservation des RUN, pauses et preuves,
        * │   restauration des seuls états actifs initiaux, contrôle des versions réelles.
        * │ - Retour arrière des artefacts et récupération après interruption, sans purge,
        * │   migration, permission métier ou redémarrage d'OpenCode ; attente et repli
        * │   incomplet signalés explicitement.
        * │ - Outil distribué et broker Python complet synchronisé avec src/ ; jeu aligné
        * │   sur 1.7.1 avec cachebuster neuf. Qualification sur installations simulées,
        * │   sans activation runtime, modification de profil réel ou publication Git.

        * │ ## 1.7.0 - 2026-10-20

        * │ **préparation source**

        * │ - En-tête CENTRE D’OBSERVATION agrandi et gras ; suppression des textes d'accueil.
        * │ - Commandes Démarrer/Arrêter et Redémarrer pour contrôleur, superviseur et broker,
        * │   avec unités fixes, identité des services et garde temporaire de quiescence.
        * │   Broker commandé par le MCP natif ; aucun redémarrage d'OpenCode.
        * │ - Carte Web avec état et redémarrage indépendant, confirmé après reconnexion.
        * │ - Archivage et suppression logique des lignes admissibles dans un catalogue
        * │   privé du moniteur, menu ARCHIVES et désarchivage des RUN sans reprise métier.
        * │   Aucune modification des sources OpenSpec observées, des RUN réels ou des preuves.
        * │ - Alignement des briques et du plugin sur 1.7.0 avec cachebuster neuf ; préparation
        * │   source et tests sur fixtures, sans déploiement ou migration du runtime réel.

        * │ ## 1.7.0 - 2026-10-20

        * │ **préparation source**

        * │ - Reprise d'un RUN après STOP et libération réconciliée : la suspension de la
        * │   génération close reste dans l'historique et ne bloque plus sa nouvelle
        * │   réservation par le même propriétaire, y compris après redémarrage.
        * │ - Conservation des suspensions actives, gels globaux, contrôles de propriétaire,
        * │   génération, dépendances et ressources ; aucune permission native héritée.
        * │ - Régressions registre et HTTP et alignement des briques distribuées sur 1.7.0
        * │   avec cachebuster neuf. Les travaux de monitoring 1.6.3 sont conservés.
        * │ - Aucun changement de schéma, migration, publication Git ou activation runtime
        * │   effectué par cette préparation source SCM.

        * │ ## 1.6.3 - 2026-10-20

        * │ **préparation source**

        * │ - Monitoring préparé ou vérifié dès la résolution du workspace, avant PLLM,
        * │   santé OpenCode et prévols modèle/MCP, y compris en reprise et lors de la
        * │   réutilisation du contrôleur et du superviseur.
        * │ - Tentative bornée et preuves unité/page/version/workspace rapportées avant
        * │   les contrôles amont ; une panne amont conserve le service web indépendant.
        * │ - Toutes les briques et leurs supports alignés sur 1.6.3 avec cachebuster neuf.
        * │   Aucun déploiement réel, changement de schéma ou migration des RUN actifs.

        * │ ## 1.6.2 - 2026-10-20

        * │ - Réconciliation de démarrage : un index local des événements évite les
        * │   relectures complètes du journal pour chaque approbation historique sous le
        * │   verrou du magasin, qui pouvaient faire expirer `broker_readiness`.
        * │ - Conservation des contrôles d’intégrité, des expirations persistées avant
        * │   journalisation, des erreurs signalées et des décisions corrélées existantes.
        * │ - Régressions synthétiques sur les lectures, réparations, expirations et échecs ;
        * │   alignement des briques distribuées sur 1.6.2 avec un nouveau cachebuster.

        * │ ## 1.6.1 - 2026-10-20

        * │ **préparation source**

        * │ - /cab start prépare et démarre explicitement le service systemd indépendant
        * │   du monitoring, sans activation au login ; instance conforme réutilisée sans
        * │   redémarrage et configuration existante préservée.
        * │ - Identité HTTP publique du workspace pour vérifier service, page et version ;
        * │   URL réelle et erreurs de monitoring affichées séparément du statut CAB.
        * │ - /cab stop et les réinitialisations conservent le moniteur et ses connexions
        * │   pour afficher les autres composants indisponibles. Aucun couplage systemd,
        * │   arrêt ou redémarrage implicite des autres briques.
        * │ - Jeu source aligné sur 1.6.1 avec cachebuster neuf, tests de distribution et
        * │   paquet isolé complet ; fonctionnalités STATS et purge manuelle conservées.
        * │   Aucun déploiement, service actif, migration ou publication modifié par SCM.

        * │ ## 1.6.0 - 2026-10-20

        * │ **préparation source**

        * │ - Menu STATS sous MONITOR et page statistique avec sélections courant,
        * │   dernière livraison, 24 h/7 j/30 j et filtre RUN. Sources native/importées
        * │   séparées, couverture et fraîcheur visibles ; cumuls hors fenêtre explicites.
        * │ - Purge manuelle des historiques statistiques antérieurs à 1/3/7/30/365 jours,
        * │   avec prévisualisation, jeton expirant, confirmation, recontrôle et reçu par
        * │   magasin. Contextes actifs ou référencés, états opérationnels, preuves et
        * │   agrégats globaux protégés ; fichiers JSON conservés et rétention native
        * │   inchangée à 30 jours. Suppression irréversible sans sauvegarde préalable.
        * │ - Imports et écritures sérialisés pendant la purge, remplacements atomiques
        * │   privés et erreurs partielles explicites ; POST locaux protégés contre les
        * │   requêtes interorigine, sans cible arbitraire ni purge automatique.
        * │ - Briques, supports et plugin alignés sur 1.6.0 avec cachebuster neuf.
        * │   Préparation source uniquement, sans installation, migration active,
        * │   publication ou opération Git.

        * │ ## 1.5.0 - 2026-10-20

        * │ **préparation source**

        * │ - Cycle de onze étapes nommé et persistant par job, avec retours explicites,
        * │   historique borné et déclarations concurrentes protégées ; anciens jobs
        * │   sans étape conservés. Le gate terminal et les permissions restent distincts.
        * │ - Tableau web ETAT / ÉTAPE / tâches cochées ; phase technique dans le détail,
        * │   catalogue et historique consultables, versions réellement observées de chaque
        * │   brique ; lignes WAITING jaunes et BLOCKED rouges, blocage prioritaire sur
        * │   une attente. Version 1.5.0 conservée, sans installation sur les services actifs.

        * │ - CAB Monitor indépendant, sans LLM, sur loopback et port configurable 8790
        * │   par défaut : interface responsive, état des briques, RUN et changes,
        * │   filtres, tâches cochées X/Y, phase observée et chronologie corrélée.
        * │ - Flux SSE filtré du contrôleur et diffusion vers les navigateurs, avec
        * │   réconciliation périodique, fraîcheur et ruptures de couverture explicites.
        * │   Journal borné sans commandes, messages ou sorties ; observation sans
        * │   décision, permission, relance ou mutation métier.
        * │ - Limite effective de commande dans les statuts publics et sur la page,
        * │   en unités UTF-16 ; défaut 16 384, absence affichée comme indisponible.
        * │ - Sources, tests, supports et briques alignés sur 1.5.0 avec cachebuster neuf.
        * │   Modèle de service du moniteur distribué séparément ; aucune installation,
        * │   migration de runtime, publication ou modification des services actifs.

        * │ ## 1.4.0 - 2026-10-20

        * │ **préparation source**

        * │ - Opérations consommées ou invalidées écartées avant toute nouvelle admission :
        * │   le polling ne réinscrit plus une session historique après sa réconciliation.
        * │   Test de régression sur plusieurs sondages, sans nouvelle permission.
        * │ - Limite de commande du contrôleur configurable par
        * │   `OC_Codex_MAX_COMMAND_LENGTH` (alias `OC_CGPT_MAX_COMMAND_LENGTH`),
        * │   16 384 unités UTF-16 par défaut ; `2000` rétablit le seuil précédent.
        * │   Configuration invalide refusée au démarrage et dépassement signalé par
        * │   HTTP 400 JSON avant enregistrement, sur les demandes et rappels historiques
        * │   et par RUN. Diagnostic de notification broker filtré, tests aux bornes et
        * │   règle commande exacte / décision corrélée / permission `once` unique conservée.
        * │ - Incrément de 0.1.0 de toutes les briques CAB : broker, modules, contrôleur,
        * │   superviseur, scripts, plugin, commande et unités alignés sur 1.4.0.
        * │   Bloc de concurrence du protocole local synchronisé avec la référence
        * │   distribuée ; schémas, contrats de permission et historiques conservés.
        * │   Cette préparation source ne déploie ni ne publie de composant.

        * │ ## 1.3.0 - 2026-10-17

        * │ **préparation source**

        * │ - Coordination atomique par ressource : portées déclarées distinctes des accès actifs, lectures compatibles, écritures exclusives, FIFO entre conflits et promotion sûre des fichiers privés. Les RUN indépendants continuent pendant validations, synchronisation, archivage et publication ciblés.
        * │ - Révisions et preuves ciblées, suivi des écritures à publier, corrections approuvées dans un ensemble détenu, reçus durables et REPORT. Une fin native inconnue conserve ses protections ; décisions, ask/once et gates restent obligatoires.
        * │ - Gel global limité à réconciliation commune, maintenance partagée, pause ou arrêt globaux explicites. Pause/arrêt ciblés et supervision préservent les pairs. Registre schéma 4, migration et sauvegarde privées, retour arrière contrôlé ; anciennes acquisitions d'intégration globale refusées dans resource-scoped-v1.
        * │ - Statistiques intégrées de contention et d'exceptions, fenêtres natives 24 h/7 j/30 j, courant et dernière livraison observée. /cab stats, statslast, stats 24, stats7 et stats30 restent en lecture seule. Import local filtré/idempotent de l'audit arrêté, sources séparées, lacunes explicites et quotas partagés comparables.
        * │ - Toutes les briques sources, commandes, protocoles et supports de distribution sont alignés sur 1.3.0. Qualification isolée et archivages avec rapports ; aucun Git, déploiement, migration active, propagation interprojets ou intervention sur les RUN actifs.

        * │ ## 1.2.1 - 2026-10-16

        * │ **préparation source**

        * │ - Ajouter `/cab status` et son filtre exact `--run <run_id>` : tableau français
        * │   horodaté avec réalisé, en cours, restant et statut explicite par RUN.
        * │ - Recouper preuves et observations actuelles ; afficher le pair réellement
        * │   bloquant, distinguer orchestrateur actif/codeur idle et écarter les anciennes
        * │   attentes levées. Signaler contradictions et indisponibilités sans déduction.
        * │ - Consultation ponctuelle en lecture seule, hors boucle de pilotage, sans
        * │   message, permission, écriture, nouvelle session ou action de cycle de vie.
        * │ - Aligner briques distribuées, commande, manifeste, unités et attentes de tests
        * │   sur 1.2.1. Aucun déploiement, migration ou intervention sur les RUN actifs.

        * │ ## 1.2.0 - 2026-10-16

        * │ **préparation source**

        * │ - Alignement des 14 modules, de pyproject, du manifeste avec cachebuster neuf,
        * │   de la commande `/cab`, des descriptions systemd et des cadrages sur 1.2.0.
        * │ - Premier lot de réduction de l'exclusion : préparation avant drainage,
        * │   prochain jalon stable prouvé, diagnostics par RUN via `/integration-status`
        * │   et observations natives regroupées avec recontrôles de divergence.
        * │ - Libération publiée et entrée en `REPORT` atomiques via `completion` et
        * │   référence attendue ; reçu durable idempotent, génération renouvelée et
        * │   ressources réduites au seul rapport. Registre schéma 3, lecture 1/2/3,
        * │   interfaces historiques conservées et retour arrière à réconcilier.
        * │ - Protocole aligné : validations combinées et publication sous exclusion,
        * │   statistiques et gate après libération. Sources et tests isolés uniquement,
        * │   sans déploiement, migration de RUN actif ni validation sur instantané.
        * │ - Schémas broker et protocole MCP inchangés ; archives et références
        * │   historiques conservées. Aucun cache installé, service ou RUN modifié.

        * │ ## 1.1.0 - 2026-10-15

        * │ **préparation source du 2026-10-15**

        * │ - Alignement demandé des briques, du manifeste, des unités systemd et de la
        * │   commande `/cab` sur `1.1.0`, avec cachebuster neuf pour le plugin.
        * │ - Statistiques intégrées au contrôleur : agrégats persistants filtrés, exports
        * │   JSON et brouillon Markdown par contexte, latences médiane/p95, couverture
        * │   inconnue et déduplication SSE, sans RUN d'observation ni appel LLM supplémentaire.
        * │ - File FIFO d'intégration, réduction quiescente des ressources et phase
        * │   documentaire après publication pour finaliser le rapport hors exclusion globale.
        * │   Les mandats unitaires, once, rapport vérifié et gate restent obligatoires.
        * │ - Cadrages et distribution source alignés ; registre schéma 2 pour les nouvelles
        * │   transitions, lecture des schémas 1/2. Aucun déploiement ni migration de RUN actif,
        * │   aucune publication Git ; les références historiques des correctifs sont conservées.

        * │ ## 1.0.1 - 2026-10-14

        * │ - Garde des permissions natives des jobs armés avant admission, approbation
        * │   manuelle/automatique et transmission de `once` ; refus explicite des règles
        * │   absentes, permissives, invalides ou indisponibles et contrôle de la candidate
        * │   avant prévol. Les décisions consommées et la remédiation CISMP3 existante
        * │   restent préservées.
        * │ - Réactivation sûre documentée : `noReply`, PATCH des règles `ask`, lecture
        * │   native puis génération sans réécriture par `tools: true`.
        * │ - Alignement des briques distribuées sur `1.0.1` avec cachebuster neuf,
        * │   sans nouvelle dépendance, migration, changement de schéma ou protocole MCP.
        * │   Une règle finale globale `ask` est exigée pour le type natif concerné ;
        * │   les usages sans job armé conservent leur compatibilité. Aucune mise en
        * │   service sur les RUN actifs ; une dérive externe après contrôle reste hors
        * │   garantie atomique de CAB.

        * │ ## 1.0.0 - 2026-10-13

        * │ - Schémas d'architecture fonctionnelle et technique détaillée de PROJECT.md
        * │   et README.md alignés sur les sessions parallèles, le broker unique, les
        * │   réservations, les contextes par RUN et la barrière d'intégration.

        * │ - Plusieurs RUN CISMP dans un OpenCode et un broker stdio communs : réservation
        * │   atomique des changes et intentions, ressources en lecture/écriture et dépendances.
        * │ - Contextes de jobs, permissions once, décisions, générations, gates et reprises
        * │   séparés ; intégration commune exclusive et libération après preuves.
        * │ - Readiness et supervision par RUN ; purge globale refusée si un change reste
        * │   réservé ; pas de redémarrage aveugle par le healthcheck en mode concurrent.
        * │ - Commande, skills et distribution actualisés ; prompts pilotés des huit projets
        * │   synchronisés, CISM, CAISM et les prompts directs conservés.
        * │ - Compatibilité du mode historique unique. Le profil concurrent utilise un seul
        * │   contexte de répertoire ; worktrees et déploiement restent hors qualification.
        * │ - Sources préparées et vérifiées localement ; aucune installation de profil,
        * │   activation de service, opération Git ou publication de release effectuée.

        * │ ## 0.87.2 - 2026-10-10

        * │ - Prévol de récupération divergent : conserver la candidate, le même job, le RUN et le runtime, sans renouvellement ni purge.
        * │ - Retry explicite après refus sans effet, identifiants neufs, preuves natives séparées par une frontière vérifiée et gel jusqu'au prévol exact.
        * │ - Protocole, cadrages et tests alignés ; version 0.87.2 synchronisée. Le remplacement initial CISMP reste inchangé. Aucun déploiement ni publication.

        * │ ## 0.87.1 - 2026-10-10

        * │ - Correctif source 1.0.2 : retry accepte un refus REJECTED obtenu par
        * │   poll_approval/get_approval après timeout MCP, corrélé à une décision locale
        * │   rejected non consommée. Candidate, job, gel et frontières natives conservés ;
        * │   timeout seul, polling divergent, preuve perdue et effets restent refusés.
        * │ - Huit ancien protocole local, skill et commande CAB alignés ; arrêt ciblé
        * │   explicite du développeur distingué de retry. Briques distribuées 1.0.2 et
        * │   cachebuster neuf, sans migration, nouvelle dépendance, installation ou
        * │   intervention sur les RUN actifs.

        * │ - Corrections ACSM du 2026-10-13 : validation des contrats persistés avant
        * │   HTTP et interactions externes ; refus explicite des racines, structures
        * │   et types invalides, sans divulgation ni réécriture du fichier.
        * │ - Statut du superviseur complété par le jalon, le gate observé et un compteur
        * │   persistant des émissions de reprise, conservé au redémarrage et au transfert
        * │   du même job. Ancien compteur inconnu, nouveau job à zéro et émission interdite
        * │   en cas d'échec de persistance ; règles de relance et permissions préservées.
        * │ - Deltas actifs rapprochés des références 0.87.2, exigences longues réparties
        * │   sans perte de clauses ou de scénarios et inventaire PROJECT complété.
        * │   Étape initiale de correction sans incrément de version, archivage, publication
        * │   ou déploiement. Les quatre propositions approuvées et les trois changes
        * │   historiques finalisés ont ensuite été archivés le 2026-10-13, chacun avec
        * │   son rapport STATISTIQUES.md vérifié ; les références restent inchangées.

        * │ - Correction CGP-20261010-05 à 07 : le gate refuse les demandes locales
        * │   indécises même avec un ancien compteur broker nul ; le healthcheck et le
        * │   superviseur acceptent la même URL de base ou `/status`, avec les alias
        * │   historiques et le slash final.
        * │ - Activité SSE corrélée à la session du job : trafic étranger, heartbeats et
        * │   trames non exploitables ne retardent plus sa reprise. L'ancienne activité
        * │   est invalidée lors d'un changement de contexte ; gel de récupération et
        * │   décisions unitaires préservés, sans migration ni nouvelle dépendance.
        * │ - Régressions isolées avec services simulés ; version source 0.87.1 conservée,
        * │   sans publication, installation de profil ni intervention sur un service réel.

        * │ - Récupération automatique orchestrée après prévol divergent ou incomplet
        * │   prouvé et refusé sans effet, notamment champs et délais prescrits omis.
        * │   Le double écart `true` / `change_id` n'est plus requis ; une nouvelle
        * │   divergence sûre renouvelle la procédure sans terminer le RUN parent.
        * │ - Checkpoint métier, identifiants neufs, prévol exact, décisions explicites
        * │   et gardes de purge conservés. Un délai MCP seul reste traité par polling ;
        * │   effets inconnus, preuves absentes ou purge partielle bloquent la reprise.
        * │ - Briques versionnées alignées sur `0.87.1`, nouveau cachebuster du plugin,
        * │   tests de protocole et de refus HTTP. Aucun nouvel endpoint, schéma,
        * │   déploiement, purge réelle ou publication.

        * │ - Protocole des sessions pilotées extrait vers ancien protocole local dans
        * │   les huit projets et templates possédant AGENTS.md. Les règles générales
        * │   imposent la lecture du document local ; les contrats techniques, cadences,
        * │   mandats, récupération et clôture y sont regroupés. Les tests de distribution
        * │   vérifient le renvoi et le contenu dédié, sans déclencher de session pilotée.
        * │   Le document est facultatif à l'échelle du projet et réservé aux besoins de
        * │   pilotage ; son absence ne bloque pas les autres projets ou les sessions directes.

        * │ - Correction CGP-05 : seule l'absence de `controller-job.json` autorise un
        * │   démarrage sans job. Un JSON malformé ou une autre erreur de lecture refuse
        * │   désormais le démarrage avant HTTP et les interactions avec les composants
        * │   pilotés, avec un diagnostic sans contenu persistant ni chemin runtime.
        * │ - Contrats valides, gel, sessions révoquées et fichiers en erreur préservés ;
        * │   aucune réparation automatique, migration ou nouvelle dépendance.
        * │ - Tests isolés de restauration et de non-divulgation, puis alignement des
        * │   composants versionnés sur `0.87.0` avec nouveau cachebuster du plugin,
        * │   sans installation de profil, déploiement de service ni changement de schéma.

        * │ - Exception de protocole après récupération CAB échouée prouvant `true` au
        * │   lieu de `/usr/bin/true` et un `change_id` divergent : nouvelle session CAB
        * │   autorisée après neutralisation du contexte et purge des deux espaces runtime
        * │   résolus, checkpoint métier et preuves préservés hors purge.
        * │ - Nouveau job et prévol exact avec le bon change avant reprise au premier
        * │   jalon non prouvé, sans rejouer les écritures validées. Les reprises ordinaires
        * │   restent sans purge ; gardes, API et outil de purge inchangés. Versions
        * │   distribuées alignées sur `0.86.9`, sans déploiement ni purge réelle.

        * │ - Protocole CAB : benchmark PLLM retenté toutes les 30 minutes sans limite
        * │   jusqu'à reprise sûre du même RUN ou arrêt explicite ; checkpoint des
        * │   tentatives, supervision maintenue et contrôles CAB requis avant reprise.
        * │ - SSE en temps réel et contrôle des demandes/rapports toutes les 3 secondes ;
        * │   vérifications de progression pendant analyse/rédaction espacées de
        * │   7 secondes fixes, indépendamment de la boucle CAB.
        * │ - Sondes statistiques toutes les 30 minutes sans arrêter le travail pour
        * │   attendre le créneau ; leur échec reste distinct d'un échec du benchmark PLLM.
        * │ - Alignement des briques distribuées sur `0.86.8` avec nouveau cachebuster du
        * │   plugin et contrôles de distribution. Évolution du protocole de
        * │   l'orchestrateur sans nouvel automate PLLM ni déploiement de service.

        * │ - Récupération explicite de session dans le même job par `/job/recover`, en
        * │   deux phases avec contexte et prévol natif vérifiés. Jalons, périmètre et
        * │   corrélation stricte conservés ; anciennes autorisations invalidées, gate
        * │   ouvert et gel persistant en cas de preuve manquante.
        * │ - Refus des validations hors session, suspension du superviseur pendant le
        * │   prévol et verrou des outils natifs pour les mandats lecture seule.
        * │ - Tests HTTP isolés de récupération, de refus, de concurrence et de reprise.
        * │   Correctif source sans publication, installation ni nouvelle dépendance.
        * │ - Alignement du broker, du contrôleur, du superviseur, du plugin, de la
        * │   commande `/cab` et du projet sur `0.86.7` pour ce correctif, avec nouveau
        * │   cachebuster du plugin. Schémas de persistance et protocole MCP inchangés.

        * │ - Rappels en mode manuel : aucun thread ni tour Codex auxiliaire ; la
        * │   décision reste réservée à l'orchestrateur principal sur l'interface HTTP.
        * │   Mode automatique, corrélation et consommation unique préservés.
        * │ - Régression HTTP des rappels répétés, de l'absence de RPC Codex et de la
        * │   décision explicite unique. Incrément de toutes les briques versionnées
        * │   de `0.86.5` à `0.86.6`, sans changement des schémas ni du protocole MCP.
        * │ - Nouvelle session CAB : purge complète de l'ancien runtime, incluant
        * │   approbations, journal, checkpoints, jobs, rappels et conflits Syncthing.
        * │   La persistance reste assurée pendant un RUN et sa reprise.
        * │ - Outil de purge distribué avec le plugin, contrôles d'inactivité et de
        * │   verrou avant suppression, refus des cibles invalides et protection des
        * │   fichiers extérieurs. Nouvelle session maîtresse et test CAB obligatoire.
        * │ - Alignement du protocole AGENTS, de la skill, de `/cab start` et des cadrages.
        * │ - Incrément des briques CAB de `0.86.4` à `0.86.5` ; schémas et protocole MCP
        * │   inchangés. Suppression historique sans sauvegarde acceptée ; aucune
        * │   publication ou modification Syncthing incluse.

        * │ ## 0.86.4 - 2026-10-05

        * │ - Recherches de présence indexées dans les appels de liste d'approbations :
        * │   une seule lecture initiale d'un journal cohérent remplace les relectures
        * │   par approbation sous le verrou du magasin, même si la réponse est filtrée.
        * │ - Index local à chaque appel et actualisé après écriture durable réussie ;
        * │   expirations, réparations, erreurs, intégrité des append et résultats préservés.
        * │   Aucun accès au journal pour un magasin vide.
        * │ - Tests isolés de liste, d'idempotence, de persistance et d'erreurs, avec une
        * │   fixture représentative et un contrôle déterministe du nombre de lectures.
        * │ - Alignement du broker, du contrôleur, du superviseur, du plugin, de `/cab`
        * │   et de `pyproject.toml` sur `0.86.4` ; schémas et protocole MCP inchangés.

        * │ ## 0.86.3 - 2026-10-03

        * │ - Recherches d'événements indexées dans la première boucle de réparation
        * │   post-crash : un journal déjà cohérent n'est plus relu pour chaque
        * │   approbation avant l'initialisation MCP.
        * │ - Index temporaire actualisé seulement après une écriture durable réussie ;
        * │   récupération synchrone, contrôles de cohérence et d'intégrité, verrous et
        * │   autres réparations conservés.
        * │ - Tests isolés de récupération, d'idempotence, d'erreurs et d'initialisation
        * │   MCP, avec contrôle du nombre de lectures du journal.
        * │ - Alignement du broker, du contrôleur, du superviseur, du plugin, de `/cab`
        * │   et de `pyproject.toml` sur `0.86.3` ; schémas et protocole MCP inchangés.

        * │ ## 0.85.3 - 2026-09-29

        * │ - Option booléenne `strictCommands` dans le contrat de job, persistée et
        * │   exposée dans son état public. Pour la session et le répertoire concernés,
        * │   seule la commande exacte approuvée est corrélée ; tout suffixe, y compris
        * │   l'instrumentation de sortie OpenCode, reste sans approbation native.
        * │ - Le comportement instrumenté existant est conservé lorsque l'option est
        * │   absente ou vaut `false` ; les valeurs non booléennes sont refusées.
        * │ - Tests HTTP du refus des suffixes, de l'approbation de la commande exacte,
        * │   de la consommation unique et de la compatibilité du mode existant.
        * │ - Alignement du broker, du contrôleur, du superviseur, du plugin et de `/cab`
        * │   sur `0.85.3` ; versions de schéma et protocole MCP inchangées.

        * │ ## 0.85.2 - 2026-09-29

        * │ - Intégration de `coding-session-statistics` au plugin CAB, avec lecture native
        * │   des quotas Codex et sans dépendance à Tools Codex ou au skill `cgpt`.
        * │ - Le protocole impose un `STATISTIQUES.md` par archive OpenSpec réussie, avec
        * │   relevés finaux après archivage et preuve du rapport avant clôture normale.
        * │ - Données absentes explicites et reprise d'un rapport échoué sans réarchivage.
        * │ - Alignement du broker, du contrôleur, du superviseur, du plugin et de `/cab`
        * │   sur `0.85.2` ; aucun changement des versions de schéma ou de protocole MCP.

        * │ ## 0.85.1 - 2026-09-25

        * │ - `/cab update` installe ou actualise atomiquement le superviseur et son unité
        * │   systemd utilisateur, sans activer ni démarrer le service.
        * │ - Son résumé compare désormais aussi les versions distante et locale du
        * │   superviseur.
        * │ - Alignement du broker, du contrôleur, du superviseur, du plugin et de `/cab`
        * │   sur `0.85.1`.

        * │ ## 0.84.4 - 2026-09-23

        * │ - Le contrôleur exige désormais un gate terminal local avant une clôture CAB
        * │   normale et expose son état via `/status`.
        * │ - Le gate refuse une clôture sans état terminal explicite, sans readiness
        * │   broker ou avec validation active ou en attente.
        * │ - Alignement du broker, du contrôleur, du plugin et de `/cab` sur `0.84.4`.

        * │ ## 0.84.3 - 2026-09-21

        * │ - `/cab start` vérifie avant toute session persistante que le fournisseur, le
        * │   modèle et le niveau de raisonnement configurés dans OpenCode répondent
        * │   effectivement dans un prévol sans outil ni accès au projet.
        * │ - En cas de preuve absente ou divergente, CAB publie `CAB_INACTIF` sans lancer
        * │   de session pilotée.
        * │ - Alignement du broker, du contrôleur et des commandes sur la version `0.84.3`.

        * │ ## 0.84.2 - 2026-09-21

        * │ - `/cab update` affiche les versions GitHub et locales du plugin CAB, du
        * │   contrôleur, du broker actif et de la commande CAB.
        * │ - Alignement du broker, du contrôleur et des commandes sur la version `0.84.2`.

        * │ ## 0.84.1 - 2026-09-21

        * │ - `/cab update` migre de façon réversible la marketplace CAB locale vers sa
        * │   source GitHub, actualise son instantané puis réinstalle le plugin si nécessaire.
        * │ - Alignement du broker, du contrôleur et des commandes sur la version `0.84.1`.

        * │ ## 0.84.0 - 2026-09-21

        * │ - `/cab update` synchronise la commande de profil avec
        * │   `AzenorPixs/cab-codex-plugins` au lieu d'une source incorrecte.
        * │ - Alignement du broker, du contrôleur et des commandes sur la version `0.84.0`.

        * │ ## 0.74.0 - 2026-09-19

        * │ - `/cab update` vérifie désormais aussi la commande CAB du profil Codex face à
        * │   `AzenorPixs/tools-codex` et la remplace atomiquement si GitHub est plus récent.
        * │ - Alignement du broker, du contrôleur et du plugin sur la version `0.74.0`.

        * │ ## 0.73.0 - 2026-09-19

        * │ - Ajout de `/cab update`, qui compare la version du plugin CAB et celle de sa
        * │   marketplace avant de déléguer une mise à niveau nécessaire à Codex.
        * │ - Alignement du broker, du contrôleur et du plugin sur la version `0.73.0`.

        * │ ## 0.72.1 - 2026-09-14

        * │ - Le contrôleur corrèle désormais une commande Bash lorsque OpenCode ajoute
        * │   uniquement son instrumentation de sortie déterministe reconnue.
        * │ - Toute autre transformation de commande reste non corrélée et ne reçoit pas
        * │   de permission native.
        * │ - Alignement du broker, du contrôleur et du plugin sur la version `0.72.1`.

        * │ ## 0.72.0 - 2026-09-14

        * │ - Le contrôleur démarre désormais en mode de décision `manual` par défaut afin
        * │   que l'orchestrateur conserve la décision corrélée de chaque mandat.
        * │ - Alignement du broker, du contrôleur et du plugin sur la version `0.72.0`.

        * │ ## 0.71.0 - 2026-09-14

        * │ - Documentation du contrôleur CAB supervisé par le service utilisateur
        * │   `cgpt-approval-bridge-controller.service`, avec redémarrage automatique et
        * │   sans processus éphémère pendant un RUN.
        * │ - Alignement de la commande `/cab` sur ce même service pour `start` et `stop`.
        * │ - Alignement du broker, du contrôleur et du plugin sur la version `0.71.0`.

        * │ ## 0.69.1 - 2026-09-14

        * │ - Le contrôleur accepte désormais toute racine de projet absolue fournie au
        * │   démarrage, sans liste codée en dur de projets pilotés.
        * │ - Conservation des protections existantes : exécution hors sandbox déclarée et
        * │   interface HTTP limitée au loopback.
        * │ - Alignement du broker, du contrôleur et du plugin sur la version `0.69.1`.

        * │ ## 0.69.0 - 2026-09-14

        * │ - Le mode de décision manuelle du contrôleur devient le comportement par défaut,
        * │   pour conserver les mandats PENDING jusqu'à une décision HTTP corrélée de
        * │   l'orchestrateur.
        * │ - Conservation du mode de décision automatique existant, de la corrélation
        * │   `requestId` / `approval_id` / `change_id` et de la consommation unique des
        * │   permissions OpenCode.
        * │ - Alignement des versions du broker, du contrôleur et du plugin sur `0.69.0`.

        * │ - Correction de la validation des mandats unitaires : une commande unique peut
        * │   désormais être validée avec une liste `files` vide.
        * │ - Passage à des mandats unitaires : Codex pilote et valide chaque opération
        * │   OpenCode, y compris l’archivage OpenSpec ; CAB ne transmet qu’une décision
        * │   corrélée à une permission native unique.
        * │ - Alignement du plugin, de la commande `/cab` et des cadrages sur la session
        * │   OpenCode persistante et l'état MCP natif `/mcp`.
        * │ - Correction de la documentation des variables du broker vers les noms
        * │   effectivement implémentés `CGPT_*`.
        * │ - Uniformisation de la terminologie utilisateur sur Codex, tout en conservant
        * │   les identifiants techniques historiques `cgpt-validation` et `CGPT_*`.
        * │ - Établissement du socle OpenSpec des capacités CAB.
        * │ - Normalisation de l'arborescence du plugin Codex.
        * │ - Déplacement de la marketplace Codex et du plugin à la racine du dépôt pour la distribution GitHub privée.
        * │ - Réparation du contrat HTTP du contrôleur local.
        * │ # 3.2.18

        * │ - Centre de notifications global PostgreSQL/Electric avec cloche animée,
        * │   navigation, expéditeur projet, purge à la lecture et questions interactives.
        * │ - Déplacement du journal CI/CD du bloc Git vers les notifications ; reçus de
        * │   réponses durables et réponses idempotentes sans commande implicite.
        * │ - Message du commit final de clôture égal au nom du change concerné.
        * │ - Choix de version confié au codeur direct ou à l'orchestrateur en piloté,
        * │   avec contrôle de l'autorité par le service et protocole CICD harmonisé.

