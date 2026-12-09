## MODIFIED Requirements

### Requirement: Cartes et suppression des métadonnées
La page Forges d’un projet prêt MUST afficher Git local, Forgejo, GitHub et GitLab, dans cet ordre, même lorsque les variables d’une forge sont absentes.
Les cartes Forgejo, GitHub et GitLab MUST afficher les variables publiques
présentes de leur famille REMOTE respective. Un fichier absent, ambigu ou
inaccessible MUST être signalé sans contenu brut. Les variables retirées
MUST disparaître de l'instantané.

#### Scenario: Accès au dépôt distant
- **WHEN** l’URL, l’utilisateur et le dépôt d’une forge sont configurés
- **THEN** le nom de la forge ouvre le dépôt à l’adresse construite à partir de ces trois valeurs.

#### Scenario: Token dans la configuration de forge
- **WHEN** une carte Forgejo, GitHub ou GitLab est affichée
- **THEN** aucune ligne Token n’est affichée dans la carte et le token reste disponible dans la configuration de la forge.

#### Scenario: Bloc de configuration du projet
- **WHEN** la fiche d’un projet est affichée
- **THEN** le bloc « Configuration » de l’accueil affiche ID, nom, langages, frameworks, publication et version depuis PostgreSQL, puis Electric.
- **AND** les langages reconnus sont représentés dans l’ordre de `PROJECT_LANGUAGES` par des logos liés à leur site officiel ; les valeurs non reconnues restent lisibles.
- **AND** les logos Debian et Docker sont affichés lorsque leur variable vaut « Yes » et renvoient vers leurs sites officiels.

#### Scenario: Chemin d’un projet initialisé
- **WHEN** un administrateur modifie le chemin d’un projet initialisé
- **THEN** CAB le conserve uniquement dans PostgreSQL, sans écrire de variable de chemin dans `project.env`, après vérification que le nouveau dossier contient un `project.env` de contenu identique.
- **AND** la clé interne et les relations sont conservées ; le bloc est actualisé par Electric et le changement est refusé si une opération est active.

#### Scenario: Édition de la configuration du projet
- **WHEN** un administrateur ouvre le stylo du bloc « Configuration »
- **THEN** il peut modifier les variables publiques du bloc dans `project.env` après une vérification réussie de la source ; CAB vérifie la révision et l’unicité de l’identifiant avant d’enregistrer et synchronise PostgreSQL puis Electric.
- **AND** un changement d’identifiant actualise l’adresse canonique sans modifier la clé interne du projet.

#### Scenario: Premier enregistrement de la configuration
- **WHEN** un administrateur ouvre l’éditeur du bloc « Configuration » d’un projet dont le fichier `project.env` est absent
- **THEN** CAB MUST ouvrir l’éditeur sans créer le fichier et MUST créer le fichier lors de l’enregistrement explicite des valeurs validées, sous le compte propriétaire du projet.
- **AND** la révision MUST distinguer le fichier absent d’un fichier vide ou apparu depuis l’ouverture. CAB MUST refuser une création concurrente sans écraser son contenu et MUST synchroniser les métadonnées après un enregistrement réussi.

#### Scenario: Métadonnées et cartes

- **WHEN** les variables d’une forge sont absentes ou insuffisantes pour identifier le dépôt distant
- **THEN** la carte reste visible avec l’état « Non configurée » et l’administrateur peut ouvrir l’éditeur existant.
- **AND** CAB ne lance aucune vérification distante depuis cette carte et ne présente ni action distante ni résultat distant périmé.

#### Scenario: Configuration puis retrait d’une forge

- **WHEN** les métadonnées publiques présentent une cible de dépôt valide
- **THEN** la carte présente le lien du dépôt, ses données et les actions dont les prérequis sont satisfaits.
- **AND** si la cible est retirée, la carte reste visible et revient à l’état « Non configurée ».

### Requirement: État des dépôts distants
Les blocs Forgejo, GitHub et GitLab MUST afficher le dernier commit de la branche distante, son horodatage, ses versions, le nombre de commits et la taille du dépôt lorsque la forge fournit ces informations. CAB MUST conserver la dernière observation en PostgreSQL et diffuser ses changements par Electric, sans exposer les tokens.

#### Scenario: Réconciliation des dépôts distants
- **WHEN** un utilisateur ouvre la page Forges d’un projet
- **THEN** CAB affiche les données enregistrées puis vérifie les dépôts configurés en arrière-plan si le délai minimal automatique est écoulé.

#### Scenario: Vérification quotidienne
- **WHEN** l’horaire quotidien aléatoire mémorisé pour une forge et un projet est atteint
- **THEN** CAB vérifie le dépôt en arrière-plan et programme la prochaine vérification 24 heures après, même si aucune page n’est ouverte.

#### Scenario: Mesure indisponible
- **WHEN** une forge ou une information est indisponible
- **THEN** CAB conserve les dernières données valides du même dépôt, signale l’indisponibilité et ne présente pas une valeur inconnue comme zéro.

#### Scenario: Tags du dernier commit sur les trois forges
- **WHEN** la lecture des tags du dépôt distant est complète
- **THEN** la ligne Tag présente les noms des tags qui pointent sur le dernier commit de la branche observée, y compris les tags annotés retournés par la forge.
- **AND** elle indique l’absence de tag si aucun ne pointe sur ce commit.

#### Scenario: Tags répartis sur plus de dix pages
- **WHEN** une forge fournit davantage de pages de tags que les dix premières
- **THEN** CAB poursuit la lecture dans une limite bornée et inclut les correspondances des pages suivantes.

#### Scenario: Lecture des tags non confirmée
- **WHEN** la lecture des tags échoue ou atteint sa limite sans confirmer la fin
- **THEN** la ligne Tag indique que la mesure est indisponible.
- **AND** la dernière liste valide reste visible si elle concerne le même commit.

### Requirement: Rafraîchissement manuel des forges

Chaque bloc de forge avec une cible de dépôt configurée MUST proposer un bouton de rafraîchissement manuel. Son icône MUST être animée pendant la vérification de cette forge, y compris lors de l’ouverture de la page et des vérifications automatiques. L’état de vérification MUST être diffusé aux pages ouvertes via PostgreSQL et Electric.

#### Scenario: Rafraîchissement demandé

- **WHEN** un utilisateur sélectionne le rafraîchissement d’une forge configurée
- **THEN** CAB vérifie son dépôt et son authentification en arrière-plan, actualise les données et arrête l’animation à la fin.

#### Scenario: Rafraîchissement GitLab et politique TLS

- **WHEN** CAB consulte le dépôt GitLab
- **THEN** CAB applique la politique TLS commune des connexions aux forges configurées.

#### Scenario: Échec d’un rafraîchissement manuel

- **WHEN** une tentative manuelle sur GitLab, GitHub ou Forgejo échoue
- **THEN** l’Overview ouvre une fenêtre avec les étapes et erreurs expurgées de cette tentative, sans nouvelle requête de rafraîchissement.
- **AND** les dernières données valides restent affichées et le diagnostic exclut les jetons, en-têtes, réponses et exceptions brutes.

#### Scenario: Rafraîchissement réussi ou automatique

- **WHEN** une tentative manuelle réussit ou que la vérification est automatique
- **THEN** l’Overview ne déclenche pas de fenêtre de diagnostic.

### Requirement: Synchronisation de branche et des tags vers une forge
Chaque bloc de forge distante avec une cible de dépôt configurée MUST proposer une action « Synchroniser » après « Envoyer ». CAB MUST présenter un aperçu de la branche cible, des commits et des tags à créer, modifier ou supprimer avant confirmation. La branche distante configurée MUST être alignée sur HEAD local et les tags distants sur tous les tags locaux ; les tags distants absents localement MUST être supprimés, sans déplacer d’autres branches. Un renommage de tag se traduit par la suppression de son ancien nom et la création du nouveau.

#### Scenario: Examiner la synchronisation
- **WHEN** l’administrateur ouvre la synchronisation d’une forge
- **THEN** CAB affiche les différences de branche et de tags sans modifier la forge.

#### Scenario: Confirmer la synchronisation
- **WHEN** l’administrateur confirme un aperçu encore valide
- **THEN** CAB synchronise la branche et les tags dans une transaction atomique et vérifie le résultat distant.
- **AND** CAB MUST utiliser les identifiants de forge qu’il gère, vérifier les références et tags locaux et distants observés, protéger chaque mise à jour par une lease explicite et demander une transaction Git atomique. CAB MUST vérifier l’état distant après l’envoi et signaler un résultat incertain sans rejeu automatique si la confirmation échoue. Les modifications non commitées MUST rester locales.

### Requirement: Authentification des forges
À l’ouverture de la page Forges d’un projet, CAB MUST afficher l’état d’authentification mémorisé pour chaque forge ayant une cible de dépôt configurée puis, lorsque l’intervalle automatique est écoulé, vérifier en arrière-plan l’identité avec ses données stockées. Le résultat MUST être conservé dans PostgreSQL et transmis par Electric. Les secrets MUST rester absents de la projection publique.

#### Scenario: Diagnostic interactif
- **WHEN** un utilisateur sélectionne l’authentification d’une forge
- **THEN** CAB ouvre une console, lance la vérification et affiche ses étapes et son résultat en direct, avec possibilité de la relancer, sans exposer le token.

#### Scenario: Modification des identifiants
- **WHEN** le compte ou le token d’une forge change
- **THEN** CAB invalide l’ancien état, planifie automatiquement une nouvelle vérification et transmet son résultat par PostgreSQL et Electric, même si une vérification précédente est encore en cours.

#### Scenario: Utilisateur ou token absent
- **WHEN** l’utilisateur ou le token de la forge est absent ou vide
- **THEN** CAB ne lance pas de tentative d’authentification, conserve l’état indéterminé `null` dans PostgreSQL et affiche « ... » via Electric.

#### Scenario: Identité vérifiée ou refusée
- **WHEN** la forge confirme l’identité attendue ou refuse l’authentification
- **THEN** le bloc affiche respectivement une coche verte ou une croix rouge.

#### Scenario: Accès Forgejo par le dépôt
- **WHEN** le token ne permet pas la lecture du profil utilisateur Forgejo
- **THEN** CAB vérifie le dépôt configuré et ne confirme l’authentification que si la réponse démontre un accès supérieur à la réponse anonyme ; un dépôt public accessible sans distinction reste non vérifié.

#### Scenario: Token GitHub ou GitLab limité au dépôt
- **WHEN** l’API du profil ne peut pas confirmer le compte configuré
- **THEN** CAB vérifie l’accès Git HTTPS au dépôt et ne confirme l’authentification que si l’accès authentifié est distinct de l’accès anonyme ; un dépôt public sans distinction reste non vérifié.

#### Scenario: Vérification indéterminée
- **WHEN** la forge est indisponible, la portée du token insuffisante ou les identifiants non configurés
- **THEN** le bloc indique que l’état n’est pas vérifié sans conclure à un échec d’authentification.

### Requirement: Envoi manuel de branche vers les forges

CAB MUST afficher le bouton « Envoyer » après le rafraîchissement de chaque forge ayant une cible de dépôt configurée et utiliser ses identifiants chiffrés. L’aperçu MUST indiquer branche cible, commit et tags. CAB MUST envoyer atomiquement la branche et les tags du commit, avec protection et vérification des références distantes. CAB MUST préserver les objets des tags annotés et contrôler la valeur distante de chaque référence modifiée.

#### Scenario: Confirmation de l’envoi

- **WHEN** l’administrateur confirme un aperçu encore valide
- **THEN** CAB actualise la branche et aligne ses tags même si la branche est déjà à jour, puis vérifie les références distantes et actualise l’état de la forge.

#### Scenario: Tag distant divergent

- **WHEN** l’aperçu observe un tag homonyme sur un autre objet
- **THEN** CAB présente les deux valeurs et les aligne lors de la confirmation de l’envoi normal, sur Forgejo, GitHub et GitLab.

#### Scenario: Envoi répété avec des références identiques

- **WHEN** l’aperçu confirmé et la forge correspondent au commit et aux tags locaux
- **THEN** CAB confirme leur égalité et actualise la carte.

#### Scenario: Tag divergent ou aperçu périmé

- **WHEN** les références confirmées ont changé
- **THEN** CAB refuse l’envoi sans écraser le tag ni appliquer de changement partiel.

#### Scenario: Résultat incertain

- **WHEN** l’envoi est interrompu ou son résultat n’est pas confirmé
- **THEN** CAB signale le résultat incertain, interdit le rejeu automatique et réconcilie sur toutes les références du reçu.
