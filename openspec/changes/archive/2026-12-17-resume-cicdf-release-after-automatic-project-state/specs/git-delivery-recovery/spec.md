## ADDED Requirements

### Requirement: Reprise administrative d’une release bloquée par le jalon automatique

CAB MUST permettre à un administrateur de prévisualiser en lecture seule puis de reprendre sur le même reçu une release CICDF dont la configuration a échoué avant inventaire, connexion et mutation si l’initialisation automatique de `PROJECT_STATE` est le seul écart attesté.

#### Scenario: Jalon automatique attesté et seul écart

- **GIVEN** la livraison a envoyé le commit et le tag, construit l’artefact et acquis les autres releases
- **AND** l’événement historique unique atteste l’initialisation automatique sur ce projet entre le gel de la configuration et l’échec
- **WHEN** l’inverse de la seule affectation canonique retrouve exactement le digest normalisé figé et sa réapplication reconstitue la configuration courante
- **AND** les identités d’artefact et de forge, les adresses de publication et les références distantes correspondent aux preuves figées
- **THEN** l’aperçu expose la preuve et l’empreinte attendue sans effet
- **AND** l’application vérifie cette empreinte sous verrou, consigne l’autorité, la justification et le `request_id`, et conserve le plan et le reçu d’échec
- **AND** CAB reprend uniquement la release concernée avec l’image, le commit et le tag existants puis poursuit les vérifications, la restitution et la clôture

#### Scenario: Preuve insuffisante ou effet protégé

- **WHEN** l’aperçu est obsolète, une autre dérive subsiste, le jalon est manuel ou non attesté, une identité diverge, la concurrence est inadmissible ou la release a émis un effet ou en porte un d’état `UNKNOWN`
- **THEN** CAB refuse la reprise et préserve le reçu et les protections

#### Scenario: Interruption ou réponse perdue

- **WHEN** un administrateur consulte la reprise avec le même `request_id` et la même intention
- **THEN** CAB restitue le même reçu sans nouvelle publication
- **AND** il refuse un changement d’intention sur cet identifiant et conserve la protection d’un effet indéterminé
