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
- **AND** CAB MUST représenter CSS par le logo de CSS Next lié à `https://www.w3.org/TR/css/` et HTML par le logo HTML5 du W3C lié à `https://html.spec.whatwg.org/`. Les liens MUST être accessibles au clavier et porter le nom du langage.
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
