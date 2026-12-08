## ADDED Requirements

### Requirement: Application des conventions ACL aux écritures OpenSpec

Les prompts qui créent, modifient, archivent ou retirent des changes ou des spécifications MUST appliquer la révision active d’ACL au périmètre autorisé. Ils MUST préserver les codes attestés, les identifiants de sous-lots et leurs preuves, et réconcilier la carte et le registre lorsqu’ils sont exploitables et affectés. Une attribution, une consolidation de code, une initialisation ou une convergence globale MUST attendre la validation explicite du volet ACL correspondant.

#### Scenario: Nouveau change sans code attesté

- **WHEN** la création d’un change sans code attesté est autorisée
- **THEN** le prompt utilise l’identifiant technique et le repère « code non attribué » dans les supports exploitables et rattache les unités aux tâches sans créer d’identifiant de sous-lot définitif
- **AND** un support absent ou squelettique reste en attente d’ACL

#### Scenario: Amendement d’une spécification

- **WHEN** une écriture autorisée du canon affecte le périmètre, la couverture ou les dépendances d’un change
- **THEN** le prompt vérifie et réconcilie les seules entrées affectées des supports exploitables à partir des sources

#### Scenario: Retrait d’une archive remplacée

- **WHEN** SCM, SCMP, FCM ou FCMP prépare un retrait
- **THEN** le prompt fait vérifier et approuver la correspondance des chemins, codes, sous-lots, tâches, preuves et destinations, en préservant les codes retirés comme réservations historiques
- **AND** il conserve l’archive si une correspondance manque ou si les supports nécessaires ne permettent pas une conservation vérifiable
- **AND** après le reçu, il vérifie les correspondances historiques, les liens, le registre et la carte

### Requirement: Reprise RCF et RCFP avec conservation de l’historique

Une nouvelle reprise RCF ou RCFP MUST conserver les artefacts, les cases historiques, les preuves et les rapports statistiques existants. Elle MUST utiliser des preuves nouvelles et suivre le parcours SCM ou SCMP sous NV. Le cadrage MUST conserver la révision de RCF ou RCFP, son empreinte et la cible d’origine.

#### Scenario: Cible archivée

- **WHEN** le développeur valide le plan d’une reprise visant un change archivé
- **THEN** le prompt crée ou réutilise un seul successeur cohérent, enregistre sa filiation et préserve l’archive d’origine
- **AND** le successeur suit les conventions ACL et produit son propre rapport de qualification

#### Scenario: Cible ouverte

- **WHEN** le développeur valide le plan d’une reprise visant un change ouvert partiellement réalisé
- **THEN** le prompt réutilise sa cible et décrit les tâches à requalifier en conservant les preuves antérieures
- **AND** il distingue les résultats actuels et les preuves historiques dans la restitution
