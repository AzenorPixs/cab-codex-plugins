## MODIFIED Requirements

### Requirement: Candidat intégral figé par livraison

Avant la construction d’une livraison CICDF, CAB MUST figer l’inventaire admissible, ses provenances, la base Git, la version et la révision qualifiée. CAB MUST protéger l’appropriation de la version et de son tag et vérifier les références attendues avant promotion.

#### Scenario: La branche avance après qualification
- **WHEN** une autre livraison fait avancer la tête visée
- **THEN** CAB applique la reprise Git sur le même RUN et compare le contenu à publier au candidat qualifié
- **AND** CAB exige les contrôles affectés lorsqu’un contenu qualifié change.

#### Scenario: Divergence des sources avant commit CICDF

- **WHEN** le worktree principal, l’index commun ou le RUN présentent des entrées différentes pour un chemin admissible
- **THEN** CAB MUST distinguer la concordance qualifiée, le rapprochement compatible à requalifier et le conflit qui exige une décision
- **AND** CAB MUST fournir les chemins, les provenances et les entrées Git nécessaires à un aperçu vérifiable
- **AND** CAB MUST isoler le candidat et MUST NOT écraser les sources ni les index de travail

#### Scenario: Rapprochement déjà couvert ou nouvelle révision

- **WHEN** la comparaison prouve que le résultat correspond exactement à l’entrée qualifiée du RUN
- **THEN** CAB MAY continuer sur cette preuve en préservant les entrées partagées
- **AND** une proposition qui change le contenu qualifié MUST être revalidée avant la publication

### Requirement: Réconciliation des branches avant publication du change

CAB MUST préparer la réconciliation dans un candidat isolé à partir du travail qualifié et de la tête observée de la cible. Il MUST requalifier les preuves affectées et vérifier les références attendues avant publication. La branche de travail privée ne fait partie des références publiées que sur mandat explicite.

#### Scenario: La cible a avancé sans conflit de contenu
- **WHEN** les modifications du change et la tête observée se réconcilient de manière compatible
- **THEN** CAB prépare le candidat dans le mandat et n’admet la publication qu’après les contrôles affectés

#### Scenario: Conflit de contenu ou tête devenue obsolète
- **WHEN** un conflit demeure ou la cible avance après l’aperçu
- **THEN** CAB présente un nouvel aperçu de la réconciliation et exige l’approbation du diff exact en cas de conflit réel

#### Scenario: Copie principale contenant du travail local
- **WHEN** la mise à jour de la copie principale compromettrait ses fichiers ou son index local
- **THEN** CAB conserve le travail local et indique les chemins qui attendent une synchronisation

#### Scenario: Avance de la cible avant Vérifications
- **WHEN** la cible a avancé et le worktree porte des écritures en attente de qualification
- **THEN** CAB MUST préparer une fusion à trois voies dans des index temporaires et vérifier les préimages et la tête avant de l’appliquer
- **AND** CAB MUST conserver le RUN, rattacher les changements compatibles aux écritures constatées et qualifier la révision résultante
- **AND** un conflit réel MUST signaler les chemins concernés et conserver la base, l’index et les fichiers du worktree

#### Scenario: Résolution d’un conflit du même RUN
- **WHEN** le propriétaire propose une résolution des chemins en conflit après lecture de l’aperçu CAB
- **THEN** CAB MUST présenter le diff du résultat et l’empreinte de ses préimages
- **AND** CAB MUST appliquer uniquement le résultat revu et autorisé si la tête et les préimages concordent encore
- **AND** le RUN MUST garder son identité et reprendre ses vérifications

#### Scenario: Refus CICDF récupérable avant commit

- **WHEN** l’admission CICDF refuse un candidat avant l’émission d’un effet Git
- **THEN** CAB MUST exposer une prochaine action de reprise, d’attente ou d’arbitrage liée au RUN et à sa tentative
- **AND** CAB MUST réexaminer les préimages et la tête avant de permettre la reprise sur le même RUN
- **AND** une résolution assistée MUST présenter les chemins et les différences à arbitrer

#### Scenario: Attente de ressource ou effet indéterminé

- **WHEN** une réservation bloque la reprise ou un effet Git reste indéterminé
- **THEN** CAB MUST fournir la condition d’attente ou le reçu à réconcilier
- **AND** un effet indéterminé MUST rester protégé jusqu’à sa réconciliation
