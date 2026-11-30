## MODIFIED Requirements

### Requirement: Responsabilité et boucle de coordination
L’agent direct et le codeur piloté autonome SHALL déclarer, publier, consulter,
vérifier et acquitter les avis dans leur mandat sans validation intermédiaire.
Les profils historiques SHALL conserver leur propriétaire jusqu’au transfert explicite.
Les consultations SHALL suivre les frontières actives du contrat commun ; un avis
SHALL NOT valider seul un critère ni lever une pause. Le parent SHALL conserver
les exceptions au cadrage et la revue finale.

#### Scenario: Réception puis revalidation
- **WHEN** un avis est consulté à une frontière active
- **THEN** le codeur vérifie la preuve et ses propres critères avant acquittement

#### Scenario: Capacité indisponible
- **WHEN** une capacité accessoire est indisponible alors que le rattachement CAB obligatoire fonctionne
- **THEN** le codeur signale la limite et poursuit les seules unités indépendantes autorisées ; une capacité CAB essentielle manquante suit l’exception de prévol

#### Scenario: Politique du parent
- **WHEN** une dépendance exige un arbitrage dépassant le cadrage autonome
- **THEN** le parent applique la politique de son mandat sans transformer les échanges courants en validations unitaires

### Requirement: Réutilisation des contrats et preuves de sélection

Les sessions MUST réutiliser les références et preuves encore valides. Une
relecture complète MUST être justifiée par un chargement exigé, une modification,
une invalidation ou une perte de contexte. Les mandats autonomes MUST rester
complets et compacts, sans validation intermédiaire ; les RUN historiques MUST
garder leur profil. Les permissions et contrôles natifs MUST être préservés ;
aucun gain de coût ou de cache MUST être annoncé sans mesure.

#### Scenario: Reprise avec preuves valides
- **WHEN** les preuves déterminantes et les contrats restent valides et accessibles
- **THEN** la session réutilise leurs références et ne recommence pas l’analyse complète des changes.
