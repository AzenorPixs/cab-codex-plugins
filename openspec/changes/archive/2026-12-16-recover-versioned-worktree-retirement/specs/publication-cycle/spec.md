## MODIFIED Requirements

### Requirement: Reprise après interblocage sur un commit attesté

CAB MUST vérifier le commit, le tag, la version, les références distantes et l’absence d’étape aval émise avant d’autoriser la reprise d’une livraison concurrente interrompue par 40P01. La continuation MUST préserver le RUN, le reçu, le commit et les étapes achevées.

#### Scenario: Interruption avant le premier effet aval

- **GIVEN** une livraison UNKNOWN dont le commit et l’alignement de version sont attestés
- **WHEN** CAB vérifie le reçu d’interruption 40P01, l’absence de dispatch aval et la concordance des références
- **THEN** la reprise autorisée poursuit les étapes aval avec le commit d’origine sans recréer de livraison.

#### Scenario: Effet aval non écarté

- **WHEN** une étape aval a été ouverte ou une référence diverge
- **THEN** CAB refuse la continuation et conserve le reçu incertain.

#### Scenario: Paquet et forges déjà vérifiés avant retrait de l’index

- **WHEN** le même reçu de livraison atteste le commit, le tag et toutes les étapes amont, et que le retrait de l’index n’a pas été émis
- **THEN** CAB MUST proposer et reprendre le seul retrait natif après vérification des préimages et des réservations
- **AND** CAB MUST conserver les preuves amont et attester la fin sur le même reçu sans rejouer le commit, les publications ou les constructions

#### Scenario: Retrait déjà attesté ou indéterminé

- **WHEN** le retrait est déjà attesté mais que la livraison attend sa preuve finale
- **THEN** CAB MUST reprendre uniquement l’attestation sur des preuves concordantes
- **AND** un retrait ou un effet aval indéterminé MUST rester protégé jusqu’à sa réconciliation

#### Scenario: Retrait d’une préimage importée avant l’envoi versionné

- **GIVEN** un reçu partiel avec commit, tag et alignement de version attestés et aucune étape aval émise
- **WHEN** le retrait est retenu sur une préimage importée qui correspond au parent d’une livraison précédente attestée, et que les références attendues concordent
- **THEN** CAB MUST reprendre le même reçu après vérification des octets, des modes et du périmètre du retrait
- **AND** CAB MUST conserver le commit, le tag, la version et les preuves terminales, et refuser toute mutation locale étrangère
