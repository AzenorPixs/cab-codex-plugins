## ADDED Requirements

### Requirement: Initialisation des dépôts de projet sur les forges

CAB MUST distinguer sur les cartes GitHub, Forgejo et GitLab un dépôt absent, un dépôt existant sans références, un dépôt contenant des références et un état non vérifiable. CAB MUST utiliser les identifiants configurés et expliquer les problèmes de namespace, de droits ou de visibilité sans divulguer le jeton ni les réponses brutes.

#### Scenario: Absence ambiguë

- **WHEN** la lecture renvoie HTTP 404 et que la visibilité sur les dépôts privés du namespace ne peut pas être attestée
- **THEN** CAB affiche un état non vérifiable et demande de vérifier le namespace, le jeton et ses droits.

#### Scenario: Premier commit local

- **WHEN** CAB vient de créer le premier commit Git local d’un projet
- **THEN** CAB tente de créer en privé, via les APIs officielles, les dépôts des forges configurées dont l’absence est établie, sans README, licence ni commit généré.
- **AND** CAB restitue les résultats des forges séparément du succès du commit et n’envoie aucune référence Git.

#### Scenario: Dépôt déjà présent ou premier commit non réalisé

- **WHEN** le dépôt existe déjà, son existence reste non vérifiable ou le commit local n’a pas été créé
- **THEN** CAB ne lance aucune création pour ce dépôt.

### Requirement: Premier envoi de l’historique sur une forge

Dans le prévol Git local vers forge distante, CAB MUST afficher le SHA intégral présenté, la branche cible, les tags concernés et la visibilité pour un premier envoi. CAB MUST utiliser une confirmation liée à cet aperçu.

#### Scenario: Dépôt absent ou vide

- **WHEN** l’administrateur confirme « Créer le dépôt et effectuer le premier push » après preuve d’absence, ou le premier push d’un dépôt déjà vide
- **THEN** CAB crée le dépôt vide si nécessaire, vérifie son identité et son état puis envoie exactement le commit et les tags confirmés.

#### Scenario: Dépôt alimenté

- **WHEN** CAB constate que le dépôt contient des références
- **THEN** CAB conserve le parcours de synchronisation et ses protections.

#### Scenario: Divergence locale ou distante

- **WHEN** le SHA local, les tags présentés ou les références distantes observées changent après l’aperçu et avant l’envoi
- **THEN** CAB refuse l’aperçu et demande une nouvelle observation.
- **AND** la transaction distante protège la création de la branche et des tags envoyés contre les mises à jour concurrentes.

#### Scenario: Reprise sur le même dépôt

- **WHEN** la création est confirmée mais le premier push échoue
- **THEN** CAB conserve l’identité du dépôt et reprend au push après une observation admissible.

#### Scenario: Réponse perdue ou état final divergent

- **WHEN** une création ou un premier push a un résultat incertain
- **THEN** CAB conserve le reçu séparant la création, le push et la vérification des références et réconcilie le résultat avant une nouvelle mutation.
