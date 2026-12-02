## MODIFIED Requirements

### Requirement: Retrait autorisé d’une archive OpenSpec

CAB MUST accepter le retrait d’une seule archive OpenSpec canonique et vérifier l’autorité, l’aperçu et les protections du dossier. Après le retrait, le chemin du rapport d’origine MUST sortir du registre SGS global. Lorsqu’une archive de remplacement déclare la conservation de ce rapport, sa contribution MUST rester dans le global avec sa provenance et son empreinte. CAB MUST recalculer le global et publier un reçu durable qui distingue retrait et recalcul.

#### Scenario: Demande portée par un RUN

- **WHEN** un prompt demande via MCP le retrait d’une archive qui figure exactement au mandat de son RUN
- **THEN** CAB MUST vérifier l’autorité du RUN et l’identité de l’archive. Si le mandat indique un remplacement, CAB MUST vérifier tous les remplacements approuvés et leurs preuves avant tout retrait.

#### Scenario: Demande manuelle

- **WHEN** un administrateur prévisualise puis confirme le retrait d’une archive via la commande SGS
- **THEN** CAB MUST vérifier la confirmation et appliquer les mêmes protections que pour un RUN.

#### Scenario: Demande interdite ou périmée

- **WHEN** l’autorité est absente, l’aperçu est périmé, l’archive est protégée par un RUN ou un bail, ou le dossier demandé est étranger
- **THEN** CAB MUST refuser l’effet.

#### Scenario: Recalcul après retrait

- **WHEN** CAB a vérifié le retrait de l’archive ciblée
- **THEN** CAB MUST retirer le chemin d’origine du manifeste global, recalculer le rapport depuis les sources restantes et vérifier l’identité du fichier publié. Sans déclaration de conservation, la contribution MUST sortir du global. Les contributions des autres archives et les reçus historiques MUST être conservés.

#### Scenario: Coexistence du rapport d’origine et de sa copie historique

- **WHEN** une archive de remplacement déclare le chemin canonique d’une archive d’origine et le SHA-256 de son rapport, et conserve une copie intègre du rapport
- **THEN** CAB MUST compter une seule contribution sous le chemin d’origine tant que l’archive d’origine existe. Une déclaration ambiguë ou un rapport manquant ou divergent MUST empêcher un retrait avec conservation.

#### Scenario: Retrait avec conservation statistique

- **WHEN** CAB vérifie une déclaration de conservation, l’égalité des rapports et la présence de la contribution d’origine dans le global courant, puis confirme le retrait
- **THEN** CAB MUST lire la copie locale sous l’archive de remplacement, identifier le chemin d’origine et le SHA-256, et vérifier que le global recalculé contient cette contribution une seule fois avant de sceller le reçu. Les autres contributions MUST rester présentes.

#### Scenario: Retrait d’une archive qui porte des contributions historiques

- **WHEN** l’archive à retirer porte encore des contributions historiques déclarées
- **THEN** CAB MUST refuser le retrait tant que ces contributions dépendent de ce dossier.

#### Scenario: Reprise sur reçu

- **WHEN** le retrait est confirmé et le recalcul doit reprendre
- **THEN** CAB MUST reprendre uniquement le recalcul sur le même reçu. Un effet de retrait incertain MUST rester protégé sans rejeu.

#### Scenario: Version distribuée

- **WHEN** CAB distribue la compétence SGS
- **THEN** elle MUST se référer à la version du paquet CAB sans numéro propre.

#### Scenario: Retrait au Nettoyage avec remplacement intégral

- **WHEN** un RUN à douze étapes porte un retrait approuvé avec au moins un remplacement archivé
- **THEN** CAB MUST exiger à l’étape 10 un reçu de retrait réussi et un recalcul SGS vérifié avant de permettre la Publication
- **AND** CAB MUST relire toutes les tâches légitimement validées de la source juste avant l’effet et vérifier que chaque tâche a un correspondant validé et une preuve attestée dans la couverture cumulée approuvée
- **AND** CAB MUST intégrer le retrait et la provenance dans le périmètre de publication du RUN

#### Scenario: Admission SGS et reprise du retrait

- **WHEN** un recalcul ou un retrait concurrent occupe le projet
- **THEN** CAB MUST différer le retrait avant tout effet
- **AND** une réconciliation sur preuve d’absence d’effet MUST conserver l’identité et le reçu initial avant toute continuation autorisée

#### Scenario: Rapport de clôture versionné avant une réconciliation

- **WHEN** la seule différence du remplacement par rapport au commit livré est son rapport de clôture `STATISTICS.md`
- **THEN** CAB MUST vérifier l’empreinte du rapport courant dans SGS, y compris si Git le suit déjà
- **AND** CAB MUST refuser toute autre différence et conserver les preuves du reçu d’origine
