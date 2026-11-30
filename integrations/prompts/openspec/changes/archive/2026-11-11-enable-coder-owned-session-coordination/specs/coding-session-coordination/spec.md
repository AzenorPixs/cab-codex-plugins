## ADDED Requirements

### Requirement: Codeur propriétaire sous mandat autonome
Les prompts pilotés MUST déléguer au codeur les déclarations, publications, réceptions
et acquittements de coordination courante lorsque le protocole qualifié le permet.
Le parent MUST intervenir uniquement pour les exceptions au cadrage et la revue finale.
Les profils historiques MUST rester explicitement distincts, sans double propriétaire.

#### Scenario: Avis de dépendance courant
- **WHEN** un codeur autonome produit une preuve dans son périmètre
- **THEN** il la publie sans validation intermédiaire du parent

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
- **WHEN** le protocole ne fournit pas la capacité autonome requise
- **THEN** le codeur signale la limite et poursuit les unités indépendantes autorisées

#### Scenario: Politique du parent
- **WHEN** une dépendance exige un arbitrage dépassant le cadrage autonome
- **THEN** le parent applique la politique de son mandat sans transformer les échanges courants en validations unitaires
