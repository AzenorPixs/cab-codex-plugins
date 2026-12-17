## ADDED Requirements

### Requirement: Preuves d’une reprise native antérieure au jalon automatique

CAB MUST reconnaître un reçu CICDF ayant subi une reprise postcommit native lors de l’admission d’une reprise ciblée de release après initialisation automatique de `PROJECT_STATE`.

#### Scenario: Effet Git de reprise et marqueurs attestés

- **GIVEN** une intention native de reprise attestée pour le même projet, RUN, reçu et version
- **AND** l’effet Git `EFFECT-<intent_id>` est complet sur le même index et correspond au reçu du commit courant après retrait du seul marqueur `intent_id`
- **AND** les étapes de vérification et de retrait restent en attente avec au plus les deux marqueurs conservatoires de cette intention
- **AND** la release a échoué avant inventaire, connexion et émission avec au plus ces marqueurs en plus de son diagnostic de configuration
- **WHEN** la preuve du seul delta canonique de `PROJECT_STATE` et celles des références et artefacts sont concordantes
- **THEN** l’aperçu restitue l’empreinte attendue et l’application bornée reprend la seule release en échec sur le même reçu
- **AND** le plan, les effets Git antérieurs et la preuve de l’échec sont conservés

#### Scenario: Provenance divergente ou émission incertaine

- **WHEN** un marqueur est sans preuve, pointe vers une autre intention, un autre reçu ou un commit différent, ou révèle un effet déjà émis ou inconnu
- **THEN** CAB refuse la reprise et conserve les protections du reçu
