## ADDED Requirements

### Requirement: Réservations exclusives par tentative d’étape

Pour les nouveaux RUN du profil par tentative, CAB MUST acquérir en bloc les chemins à écrire et les ressources exclusives déclarés à l’ouverture, avant l’exécution des travaux. CAB MUST refuser un usage exclusif hors du lot courant. Un changement du lot MUST ouvrir une nouvelle tentative dans le mandat approuvé. Les écritures soumises au gel de Publication et de Clôture MUST rester interdites selon leur contrat.

#### Scenario: Transition avec ressource concurrente

- **WHEN** une tentative validée peut être restituée et la suivante demande une ressource occupée
- **THEN** CAB restitue les réservations de la tentative sortante, maintient la prochaine en attente et ne conserve aucun lot partiel

#### Scenario: Retour ou redémarrage

- **WHEN** une tentative est remplacée après terminaison de ses effets
- **THEN** CAB rend ses baux et contrôle le lot de la nouvelle tentative, y compris une ressource précédemment utilisée

#### Scenario: Banc de test ou déploiement utilisé

- **WHEN** une tentative rend un banc utilisé ou un accès au déploiement TED
- **THEN** CAB vérifie les preuves de nettoyage applicables et conserve les preuves et points de restauration requis
- **AND** un usage ultérieur du déploiement exige un nouveau bail et la vérification d’intégrité

#### Scenario: Restitution au scellement

- **WHEN** CAB peut confirmer la clôture de l’étape 12
- **THEN** il restitue sans notification les dernières réservations dans la transaction qui scelle la clôture
- **AND** un effet non réconcilié empêche le scellement
