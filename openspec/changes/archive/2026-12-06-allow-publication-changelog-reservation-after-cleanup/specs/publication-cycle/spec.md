## ADDED Requirements

### Requirement: Réservation Changelog après passage Nettoyage
CAB MUST permettre la réservation interne du seul `CHANGELOG.md` racine lorsque l’Action Changelog ouvre sa tentative de Publication après un Nettoyage réussi et validé. Les autres réservations MUST rester interdites après Nettoyage.

#### Scenario: Première ouverture ou reprise de Publication
- **WHEN** la prochaine tentative d’ouverture de l’Action Changelog exige une écriture et que le passage Nettoyage a été validé
- **THEN** CAB réserve `CHANGELOG.md` pour la session propriétaire du RUN sur cette tentative.

#### Scenario: Réservation invalide après Nettoyage
- **WHEN** une demande ordinaire, un autre fichier ou une tentative divergente demande une réservation, ou que le Nettoyage reste en attente ou incertain
- **THEN** CAB refuse la réservation sans modifier l’index ni les reçus de publication.

### Requirement: Passage Publication avant validation du Changelog
CAB MUST ouvrir le passage Publication de la tentative avant d’enregistrer son Action Changelog, sans lancer l’envoi. CAB MUST rattacher la validation au même passage et conserver le brouillon conforme lors d’une reprise du même périmètre et de la même version, avec une sélection des sources recalculée.

#### Scenario: Journal prêt et publication en attente
- **WHEN** la Publication attend l’Action Changelog et le codeur fournit le journal indexé
- **THEN** CAB valide l’Action dans son passage avant de mettre la livraison en file.

#### Scenario: Reprise après qualification de nouvelles sources
- **WHEN** une nouvelle tentative reprend le même périmètre et la même version après un changement de la sélection des sources
- **THEN** CAB conserve les horodatages du brouillon conforme et contrôle la nouvelle sélection avant envoi.

### Requirement: Preuve de restitution du Changelog publié
CAB MUST accepter le reçu d’Action Changelog et le commit de la livraison vérifiée pour restituer la réservation de Publication après le retrait normal de l’index. Le reçu, le RUN, la version, la révision, le commit et les octets du changelog MUST concorder. Une divergence MUST conserver les protections.

#### Scenario: Retrait vérifié de l’index avant la Clôture
- **WHEN** la Publication est validée, la livraison est terminée et CAB a vérifié le retrait de l’index du RUN
- **THEN** CAB compare l’empreinte du journal écrite dans l’Action au blob du commit et au fichier local avant de restituer la réservation.

#### Scenario: Preuves manquantes ou divergentes
- **WHEN** le reçu n’est pas concordant, le retrait reste indéterminé ou le fichier local a changé après la publication
- **THEN** la Clôture conserve le refus associé aux preuves manquantes et ne reconstitue aucun état de l’index.
