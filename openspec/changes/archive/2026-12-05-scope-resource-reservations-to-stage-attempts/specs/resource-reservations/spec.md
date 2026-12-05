## MODIFIED Requirements

### Requirement: Registre des réservations actives

CAB MUST inscrire chaque réservation de fichier, ressource logique, Docker, LXC ou navigateur dans une table PostgreSQL commune. Un bail MUST durer 300 secondes après acquisition ou renouvellement accepté. Une session MUST renouveler à 240 secondes tant que le bail est nécessaire. Chaque renouvellement distinct MUST incrémenter le compteur une fois.

#### Scenario: Attribution et restitution selon le profil

- **WHEN** une session acquiert une réservation avant usage
- **THEN** le profil par tentative la rattache au RUN et à sa tentative
- **AND** les profils historiques restituent à la fin de l’usage

#### Scenario: Renouvellement concurrent et répété

- **WHEN** la session propriétaire renouvelle un bail courant puis retransmet la même demande
- **THEN** CAB enregistre une nouvelle échéance avec un seul incrément et restitue le même reçu

#### Scenario: Dernière session arrêtée

- **WHEN** aucune session n’a renouvelé ou acquis de bail depuis 300 secondes
- **THEN** aucune réservation active ne subsiste et un éventuel effet non terminé reste protégé par sa preuve opérationnelle

### Requirement: Avis et restitution

CAB MUST surveiller les baux à la seconde et appliquer l’échéance à tout nouvel usage. Un effet non terminé ou indéterminé MUST rester protégé jusqu’à réconciliation. CAB MUST auditer les restitutions de frontière sans notification de libération.

#### Scenario: Avis hors frontière

- **WHEN** le propriétaire est joignable
- **THEN** CAB l’avertit 60 secondes avant l’échéance d’un fichier et 30 secondes avant celle d’une autre ressource
- **AND** CAB adresse un avis à la restitution effective hors frontière automatique

#### Scenario: Expiration pendant une opération

- **WHEN** le bail expire alors que l’opération précédente est encore active
- **THEN** CAB retire le bail du registre actif et empêche une acquisition incompatible jusqu’à la fin vérifiée de l’opération

#### Scenario: Restitution à une frontière

- **WHEN** CAB termine la tentative sortante après vérification de ses effets
- **THEN** il retire immédiatement ses baux de la projection et enregistre la restitution pour l’audit
- **AND** il n’émet aucun avis de libération
