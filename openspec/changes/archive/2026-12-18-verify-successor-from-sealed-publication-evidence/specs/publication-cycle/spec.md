## MODIFIED Requirements

### Requirement: Clôture NV après retrait vérifié du worktree

CAB MUST utiliser le reçu Git terminal de la tentative active du même RUN comme preuve de conservation de version à la clôture d’un GIT + NV de périmètre change, lorsque le retrait du worktree est attesté par ce reçu. La version, la révision, le commit, les vérifications par forge et le retrait MUST concorder. L’admission des effets Git conserve les règles NV existantes.

#### Scenario: Version publiée différente de l’attestation initiale

- **WHEN** la Publication a conservé une version courante plus récente que l’attestation de Versionning et que le worktree a été retiré
- **THEN** CAB MUST utiliser la version du reçu terminal et conserver l’attestation initiale
- **AND** CAB MUST reprendre la seule clôture, y compris si une publication successeur scellée couvre l’avance de la branche.

#### Scenario: Reçu incomplet ou divergent

- **WHEN** la preuve du RUN, de sa génération, de la version, d’une forge, des tags ou du retrait est absente, divergente ou incertaine
- **THEN** CAB MUST maintenir la protection et laisser consultables les preuves acquises.

#### Scenario: Nouvelle consultation après interruption

- **WHEN** la même preuve est relue après interruption ou depuis deux demandes concurrentes
- **THEN** CAB MUST obtenir la même décision à preuves constantes sans réémettre d’effet Git.
#### Scenario: Révision de clôture différente du plan du successeur

- **WHEN** la révision du sceau terminal diffère de la révision publiée par un successeur sur la même branche
- **THEN** CAB MUST retrouver dans le sceau la preuve de publication du reçu successeur, vérifiée par son producteur, son RUN, sa génération, sa révision et son empreinte
- **AND** CAB MUST conserver ses vérifications d’ascendance, de branche, de forges et de continuité du changelog.
