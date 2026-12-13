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

#### Scenario: Mode exécutable selon la politique Git

- **WHEN** la restitution compare un fichier ordinaire local à un index ou à un arbre attesté
- **THEN** CAB MUST comparer ses octets et interpréter le bit exécutable selon la valeur effective de `core.fileMode` dans le dépôt
- **AND** CAB MUST conserver les droits locaux et le mode inscrit dans les objets Git, y compris un changement de mode explicitement indexé
- **AND** CAB MUST lier cette politique à l’aperçu, la vérifier de nouveau sous verrou et refuser une politique invalide ou devenue divergente.
