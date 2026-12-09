## MODIFIED Requirements

### Requirement: État des dépôts distants
Les blocs Forgejo, GitHub et GitLab MUST afficher le dernier commit de la branche distante, son horodatage, ses versions, le nombre de commits et la taille du dépôt lorsque la forge fournit ces informations. CAB MUST conserver la dernière observation en PostgreSQL et diffuser ses changements par Electric, sans exposer les tokens.

#### Scenario: Réconciliation des dépôts distants
- **WHEN** un utilisateur ouvre la page Forges d’un projet
- **THEN** CAB affiche les données enregistrées puis vérifie les dépôts en arrière-plan si le délai minimal automatique est écoulé.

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
