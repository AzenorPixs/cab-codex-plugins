## MODIFIED Requirements

### Requirement: Annulation vérifiée d’un RUN direct remplacé

CAB MUST refuser un deuxième RUN direct actif pour le même acteur, SID,
projet et change. Une admission de remplacement MUST annuler le premier
dans la même transaction si son absence d’exécution métier est prouvée.
CAB MUST conserver un reçu lié au successeur et archiver le cadrage annulé
jusqu’au retrait autorisé.

#### Scenario: Remplacement d’un cadrage sans exécution
- **WHEN** un nouveau cadrage autorisé désigne son prédécesseur sans activité
- **THEN** CAB archive son annulation et admet le successeur en une transaction.

#### Scenario: Historique du successeur livré
- **WHEN** une régularisation autorisée désigne le successeur clôturé et livré
- **THEN** CAB vérifie son archive et relie l’annulation du premier cadrage au successeur.

#### Scenario: Retrait automatique du RUN arrêté au prévol
- **GIVEN** un RUN direct resté au prévol sans écriture métier, opération ni effet Git émis
- **WHEN** son successeur explicitement lié est clôturé et sa livraison attestée
- **THEN** CAB MUST retirer le RUN initial et ses ressources privées admissibles en conservant le SID partagé, les preuves du successeur et le reçu du retrait
- **AND** CAB MUST différer le retrait tant qu’un état divergent, un bail ou un effet non réconcilié protège le RUN initial
- **AND** CAB MUST pouvoir reprendre le même retrait après une interruption sans supprimer un autre RUN
