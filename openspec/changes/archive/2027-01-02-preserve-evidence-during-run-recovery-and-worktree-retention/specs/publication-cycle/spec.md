## MODIFIED Requirements

### Requirement: Reprise persistante du retrait différé d'un worktree de session

CAB MUST inscrire le retrait différé dans le reçu d'origine avec le commit intégré, la cible et l'identité de la copie. La réussite de la publication MUST conserver le résultat de retrait comme différé tant que le retrait reste à effectuer. Le retrait MUST utiliser le même contrôle Git en publication, en clôture et après redémarrage.

#### Scenario: Réservation étrangère libérée

- **GIVEN** une publication attestée et une projection dont les seuls obstacles sont des réservations étrangères
- **WHEN** la projection redevient sûre
- **THEN** CAB MUST reprendre la projection sur le même reçu sous verrou, puis réévaluer le retrait à la clôture
- **AND** CAB MUST conserver le commit et les effets de publication acquis.

#### Scenario: Préimages de rapports attestées

- **GIVEN** le RUN clôturé, sa projection attestée et une copie de session intégrée conservée par un reçu de retrait différé
- **WHEN** les écarts locaux correspondent aux préimages et rapports attestés par ce reçu
- **THEN** CAB MUST employer les preuves de publication pour réconcilier la copie avant le retrait
- **AND** CAB MUST conserver la copie et le motif si un contenu local ne correspond pas à ces preuves.

#### Scenario: Interruption après retrait du worktree

- **GIVEN** une intention persistante et une interruption entre le retrait du worktree et celui de sa branche
- **WHEN** CAB reprend le traitement sous verrou
- **THEN** CAB MUST vérifier l'intégration et l'identité de la référence restante avant de la retirer
- **AND** CAB MUST confirmer l'absence de la référence locale, du rattachement Git et du dossier avant d'attester le retrait
- **AND** CAB MUST préserver les reçus de publication et laisser les copies protégées ou sans intention admissible à leur état observé.

#### Scenario: Retrait encore en attente lors de l’archivage définitif

- **GIVEN** la clôture du RUN et l’archive OpenSpec préparée pour un change terminé
- **WHEN** la copie privée existe sur disque, reste inscrite dans Git ou conserve sa branche de session et aucune conservation explicite n'est admissible
- **THEN** CAB MUST bloquer l’archivage définitif de la session et afficher le retrait restant
- **AND** CAB MUST conserver la publication, la copie locale et les reçus existants
- **AND** CAB MUST reprendre l’archivage et l’activation automatique admissibles après retrait vérifié, sur le même RUN et paquet

#### Scenario: Session d’un change volontairement laissé ouvert

- **WHEN** le change est effectivement encore ouvert et la session est archivable selon le parcours de blocage
- **THEN** CAB MUST laisser le worktree en place et permettre l’archivage de cette session sous les garde-fous du blocage.

#### Scenario: Retrait guidé d’une copie sans propriétaire couvert par un successeur

- **GIVEN** une copie privée CAB intégrée, sans RUN propriétaire et sans autre change actif dans la copie
- **WHEN** l’administrateur désigne le change terminé et le RUN successeur qui l’a livré
- **THEN** CAB MUST vérifier le sceau, la livraison et les forges du successeur, l’intégration du commit et la couverture exacte de chaque bloc du delta OpenSpec du change
- **AND** CAB MUST reconstruire une copie de contrôle à partir d’une sauvegarde du contenu local et de l’index avant le retrait
- **AND** CAB MUST conserver la sauvegarde restaurable et les preuves dans le reçu.

#### Scenario: Preuve de remplacement ou sauvegarde insuffisante

- **WHEN** l’identité, la présence d’un propriétaire, le change ouvert, le reçu successeur, la sauvegarde ou le contenu observé diverge
- **THEN** CAB MUST refuser l’effet restant et préserver la copie et les reçus
- **AND** une reprise MUST retrouver le même reçu et vérifier les preuves avant chaque retrait restant.

#### Scenario: Archivage avec conservation explicite

- **WHEN** la session est clôturée, la livraison et la conservation du worktree sont attestées et le demandeur choisit la conservation sur un aperçu valide
- **THEN** CAB MUST archiver en conservant le dossier, son rattachement et sa branche
- **AND** si une activation post-clôture est requise et déjà attestée, CAB MUST rattacher le reçu existant dans la même transaction que l’archivage
- **AND** CAB MUST retrouver le même reçu à demande identique et refuser un aperçu périmé ou un effet non réconcilié


### Requirement: Coûts des passages calculés en direct

CAB MUST calculer le montant en dollars par rôle et catégorie du passage à partir des tokens natifs déclarés et du tarif catalogue par million du modèle et du fournisseur applicables. CAB MUST stocker les montants par RUN et passage dans `sessions.token_costs`. Le chargement du tableau Cycle et du bloc de coûts de l’étape MUST lire cette projection persistée. Electric MUST signaler toute mise à jour de cette projection via le RUN. Les montants affichés dans Cycle et son récapitulatif MUST être rendus avec une virgule et exactement quatre décimales, arrondies au plus près, sans suffixe monétaire.

#### Scenario: Modèles successifs dans un même passage
- **WHEN** CAB observe plusieurs réglages de modèle successifs pour un rôle dans un passage
- **THEN** le premier segment commence au début exact du passage, chaque changement termine le segment précédent et commence le suivant, et le dernier se termine à la fin exacte du passage
- **AND** un modèle qui revient après un autre reste une ligne distincte
- **AND** le tableau Agents conserve les quatre colonnes tarifaires alignées sur les colonnes de coût du tableau Cycle.

#### Scenario: Montant de plusieurs modèles
- **WHEN** des mesures de tokens appartiennent à différents segments
- **THEN** CAB répartit les tokens déclarés pour chaque catégorie au prorata de la durée des segments du rôle, applique le tarif de chaque segment et arrondit seulement la somme avant de l’enregistrer et de la diffuser via Electric
- **AND** une catégorie reste sans montant si des tokens positifs rencontrent un segment de durée positive dont le tarif est indisponible, tandis que zéro token déclaré produit un montant nul.

#### Scenario: Publication déjà effectuée

- **WHEN** un passage rattache une livraison existante et attend la validation de l’agent
- **THEN** CAB MUST mesurer ce passage jusqu’à sa validation, en préservant la date et les preuves du rattachement
- **AND** pour une ancienne fenêtre nulle, la projection du coût MUST utiliser exclusivement les événements d’ouverture et de validation concordants du même passage, sans modifier les dates scellées ni les tokens natifs
