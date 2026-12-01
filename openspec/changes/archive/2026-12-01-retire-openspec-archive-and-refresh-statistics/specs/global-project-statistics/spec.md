## ADDED Requirements

### Requirement: Retrait autorisé d’une archive OpenSpec

CAB MUST accepter le retrait d’une seule archive OpenSpec canonique et vérifier l’autorité, l’aperçu et les protections du dossier. Dès le retrait, sa contribution MUST sortir du registre SGS global, quel que soit le motif. CAB MUST recalculer le global et publier un reçu durable qui distingue retrait et recalcul.

#### Scenario: Demande portée par un RUN

- **WHEN** un prompt demande via MCP le retrait d’une archive qui figure exactement au mandat de son RUN
- **THEN** CAB MUST vérifier l’autorité du RUN et l’identité de l’archive. Si le mandat indique un remplacement, CAB MUST vérifier l’archive de remplacement et ses tâches avant tout retrait.

#### Scenario: Demande manuelle

- **WHEN** un administrateur prévisualise puis confirme le retrait d’une archive via la commande SGS
- **THEN** CAB MUST vérifier la confirmation et appliquer les mêmes protections que pour un RUN.

#### Scenario: Demande interdite ou périmée

- **WHEN** l’autorité est absente, l’aperçu est périmé, l’archive est protégée par un RUN ou un bail, ou le dossier demandé est étranger
- **THEN** CAB MUST refuser l’effet.

#### Scenario: Recalcul après retrait

- **WHEN** CAB a vérifié le retrait de l’archive ciblée
- **THEN** CAB MUST retirer sa contribution du manifeste global, recalculer le rapport depuis les sources restantes et vérifier l’identité du fichier publié. Les contributions des autres archives et les reçus historiques MUST être conservés.

#### Scenario: Reprise sur reçu

- **WHEN** le retrait est confirmé et le recalcul doit reprendre
- **THEN** CAB MUST reprendre uniquement le recalcul sur le même reçu. Un effet de retrait incertain MUST rester protégé sans rejeu.

#### Scenario: Version distribuée

- **WHEN** CAB distribue la compétence SGS
- **THEN** elle MUST se référer à la version du paquet CAB sans numéro propre.
