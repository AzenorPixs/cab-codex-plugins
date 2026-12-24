## MODIFIED Requirements

### Requirement: Réconciliation de l’index privé après clôture

CAB MUST permettre un aperçu de réconciliation pour l’index Git privé
ouvert d’un RUN clos. L’aperçu MUST vérifier le reçu terminal, l’identité
et la référence de l’index, l’absence d’effets indéterminés et de réservations,
ainsi que la provenance de chaque écriture indexée ou restante.

#### Scenario: Écritures locales et publiées rapprochées

- **WHEN** les écritures sont préservées à l’identique dans la copie locale ou vérifiées dans une livraison du même projet et que l’instantané privé concorde
- **THEN** CAB MUST distinguer ces preuves dans l’aperçu et n’autoriser que le passage de l’index ciblé à RELEASED
- **AND** CAB MUST préserver l’index commun, l’instantané privé, les références et le reçu de clôture
- **AND** le RUN MAY être archivé après une nouvelle évaluation de son archivabilité

#### Scenario: Chemin archivé ou journal local avancé

- **WHEN** une écriture a été déplacée dans l’archive du change ou que son journal local contient une nouvelle livraison attestée
- **THEN** CAB MUST vérifier les octets déplacés ou reconstruire et vérifier le brouillon indexé avant la restitution

#### Scenario: Preuve devenue divergente

- **WHEN** le contenu, la référence, une réservation ou un effet diverge de l’aperçu
- **THEN** CAB MUST conserver l’index et refuser la restitution

#### Scenario: Demande native sur le RUN clos

- **WHEN** la session native propriétaire applique l’aperçu de libération de l’index privé de son RUN clos
- **THEN** CAB MUST vérifier le connecteur rattaché, le RUN et la source native avant d’atteindre la procédure de réconciliation
- **AND** les autres opérations MUST conserver les protections de leur état de RUN
- **AND** un connecteur étranger ou une source native divergente MUST être refusé

#### Scenario: Rapprochement de l’archive locale

- **WHEN** un change est archivé OpenSpec avec un index privé et des écritures attestées dans le RUN
- **THEN** CAB MUST rapprocher les chemins et leurs empreintes quelle que soit la politique de livraison
- **AND** CAB MUST tenir compte de la politique Git de comparaison des modes et conserver le mode POSIX observé dans la preuve locale
- **AND** CAB MUST conserver ses protections si des octets ou un mode significatif divergent

#### Scenario: Livraison cumulée qui préserve les écritures indexées

- **WHEN** une livraison vérifiée du même projet a enrichi un fichier de l’index privé et que la copie locale correspond à la révision livrée
- **THEN** CAB MUST vérifier que la fusion de la base, des octets indexés et de la livraison reproduit exactement le résultat publié
- **AND** pour le journal de version, CAB MUST vérifier l’entrée du change et son historique indexé à partir de la base privée
- **AND** CAB MUST refuser toute modification locale, tout conflit ou toute preuve de livraison insuffisante

#### Scenario: Horodatage du brouillon remplacé lors de la publication

- **WHEN** la seule différence entre l’entrée ajoutée à l’index privé et celle publiée pour le même change est son horodatage
- **THEN** CAB MUST vérifier le texte et l’historique du brouillon, la preuve de l’Action Changelog et les reçus de forge du commit attesté
- **AND** CAB MUST accepter une avance de l’historique publié qui préserve cette preuve, avec toutes les protections de restitution de l’index

#### Scenario: Clôture après avance publiée du journal

- **WHEN** la projection d’une livraison a été attestée et qu’une livraison ultérieure vérifiée a avancé la même branche
- **THEN** CAB MUST pouvoir restituer le passage de publication et clore le RUN si le journal courant conserve l’historique attesté du reçu
- **AND** CAB MUST préserver la copie de travail et refuser une projection initiale incomplète ou une avance insuffisamment prouvée

#### Scenario: Terminer automatiquement une clôture locale

- **WHEN** la clôture locale attend la fin d’une synchronisation statistique
- **THEN** CAB MUST conserver le même RUN et la même demande de rapport et donner la priorité à leur reprise sur une nouvelle synchronisation automatique, sans retirer le verrou détenu
- **AND** après le scellement CAB MUST tenter la restitution par la vérification d’index existante, sans commit ni publication

#### Scenario: Reprendre une restitution après interruption ou concurrence

- **WHEN** CAB redémarre après le scellement ou reçoit plusieurs demandes concurrentes de clôture du même RUN
- **THEN** CAB MUST conserver un seul reçu de clôture et reprendre la restitution sur les preuves locales disponibles
- **AND** CAB MUST conserver l’index et le motif de blocage si une preuve est divergente ou si un effet reste indéterminé

#### Scenario: Avance locale attestée du journal

- **WHEN** des actions Changelog de RUNs clôturés sans livraison ont ajouté des entrées au journal local après la capture de l’index
- **THEN** CAB MUST vérifier une chaîne non ambiguë d’empreintes des entrées et de leurs reçus jusqu’au journal courant
- **AND** CAB MUST conserver les deux index, le journal, leurs références et les reçus de clôture
- **AND** CAB MUST refuser l’application si l’aperçu est devenu périmé ou si une divergence ou un effet indéterminé subsiste.
