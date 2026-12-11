## ADDED Requirements

### Requirement: Attribution des réponses contenant plusieurs appels CAB

CAB MUST attribuer un relevé natif entier à un seul passage et un seul rôle lorsqu’une preuve unique existe. Lorsque les appels corrélés désignent plusieurs passages, la borne de réponse MAY départager les fenêtres corrélées si une seule contient cette borne.

#### Scenario: Appels visant deux passages successifs

- **WHEN** le relevé est corrélé à deux passages et que l’heure de la réponse appartient à une seule des fenêtres
- **THEN** CAB rattache la mesure une seule fois à ce passage, y compris si le compteur arrive plus tard.

#### Scenario: Corrélation ambiguë

- **WHEN** le passage unique ne peut pas être démontré
- **THEN** CAB signale l’indétermination et conserve les compteurs déjà attribués.

### Requirement: Réconciliation de la couverture tarifaire à la clôture du passage

CAB MUST recalculer la couverture tarifaire sur les bornes clôturées du passage et conserver le coût inconnu si une portion nécessaire ne peut pas être démontrée. La projection MUST conserver la distinction entre montant inconnu et zéro observé.

#### Scenario: Segment déjà ouvert au moment de la clôture

- **WHEN** le dernier segment a été observé pour le passage encore ouvert et que la borne finale du passage devient connue
- **THEN** CAB calcule les coûts justifiables sur la couverture clôturée et propage le résultat au passage, au cycle et au total de session.

#### Scenario: Projection historique répétée

- **WHEN** CAB projette à nouveau les mêmes preuves natives et tarifaires
- **THEN** les mesures attribuées et les totaux persistés restent identiques.
