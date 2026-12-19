## MODIFIED Requirements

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

