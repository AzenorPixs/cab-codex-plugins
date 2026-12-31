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

#### Scenario: Reprendre une copie Git intacte après remplacement au prévol

- **GIVEN** un RUN direct annulé avant exécution au prévol possède une copie Git privée intacte
- **WHEN** son successeur explicitement lié prépare son worktree
- **THEN** CAB MUST vérifier les preuves d’annulation et de liaison, l’identité et le commit de référence de la copie Git, sa propreté et l’absence de bail, de partage ou d’effet protégé
- **AND** CAB MUST transférer la propriété en une transaction, conserver les octets et le reçu d’annulation et rendre la même copie lors d’une demande répétée
- **AND** CAB MUST refuser un transfert divergent ou non attesté et conserver la protection de la copie et des RUN

#### Scenario: Historique du successeur livré
- **WHEN** une régularisation autorisée désigne le successeur clôturé et livré
- **THEN** CAB vérifie son archive et relie l’annulation du premier cadrage au successeur.

#### Scenario: Retrait automatique du RUN arrêté au prévol
- **GIVEN** un RUN direct resté au prévol sans écriture métier, opération ni effet Git émis
- **WHEN** son successeur explicitement lié est clôturé et sa livraison attestée
- **THEN** CAB MUST retirer le RUN initial et ses ressources privées admissibles en conservant le SID partagé, les preuves du successeur et le reçu du retrait
- **AND** CAB MUST différer le retrait tant qu’un état divergent, un bail ou un effet non réconcilié protège le RUN initial
- **AND** CAB MUST pouvoir reprendre le même retrait après une interruption sans supprimer un autre RUN

#### Scenario: Clôturer un cadrage remplacé après une qualification locale

- **WHEN** le propriétaire désigne un RUN direct mis en pause avant implémentation et un successeur clos et qualifié sur le même projet et SID natif
- **THEN** CAB MUST accepter un successeur sans livraison si ses critères et ses chemins couvrent le cadrage d’origine
- **AND** CAB MUST vérifier l’absence de travail métier ou d’effet non réconcilié du prédécesseur et enregistrer un reçu de remplacement lié au successeur
- **AND** CAB MUST conserver le RUN initial, les étapes effectivement validées, les mesures et les reçus, même si les identifiants de change diffèrent
- **AND** une demande identique MUST retrouver son reçu et un aperçu devenu divergent MUST être refusé.
