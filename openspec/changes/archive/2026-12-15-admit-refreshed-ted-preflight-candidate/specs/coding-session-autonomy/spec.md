## MODIFIED Requirements

### Requirement: Qualification TED avec migration réversible

CAB MUST vérifier la cible et la restauration avant une migration sous TED. Le Web, le runtime, le schéma et la recette MUST être attestés par un même reçu avant report. CAB MUST prendre en charge les migrations PostgreSQL additives et réversibles.

#### Scenario: Qualification de la révision mixte

- **GIVEN** la version du projet correspond à celle du service actif et l’adaptateur a attesté le point de restauration de la cible
- **WHEN** la révision contenant le build Web, le runtime et la migration additive est mise en service
- **THEN** CAB MUST vérifier les trois composants et les résultats métier sur le consommateur qui utilise cette révision
- **AND** la revue et le report MUST vérifier de nouveau la même révision active.

#### Scenario: Prévol incomplet

- **WHEN** la cible PostgreSQL, la procédure inverse ou la protection des écritures affectées ne peut pas être vérifiée
- **THEN** CAB MUST suspendre TED avant toute mutation et indiquer le prérequis manquant.

#### Scenario: Échec de recette et retour arrière

- **WHEN** un échec connu impose le retour à l’état initial
- **THEN** CAB MUST vérifier la restauration des trois composants et la préservation des données préexistantes avant de libérer la cible
- **AND** la restauration MUST se limiter au périmètre autorisé de la migration.

#### Scenario: Interruption ou dérive pendant un effet

- **WHEN** la bascule est interrompue ou un composant actif diverge de l’intention durable
- **THEN** CAB MUST conserver la protection et refuser le report
- **AND** la reprise MUST partir de l’état observé de la même opération, sans réexécuter un effet indéterminé.

#### Scenario: Portail Web sans migration

- **WHEN** un changement qualifie un portail dont seul le build Web évolue
- **THEN** le profil Web statique MUST conserver son prévol et son mode de restauration.

#### Scenario: Renouveler un prévol inutilisé après mise à jour de la cible

- **GIVEN** le RUN possède un prévol Web actif et inutilisé, et une version plus récente du même consommateur est vérifiée
- **WHEN** la source correspond à cette version et le RUN demande le réalignement sous ses réservations et avec l’empreinte du reçu antérieur
- **THEN** CAB MUST vérifier à nouveau le candidat, la cible et le point de restauration selon le même profil, y compris le runtime et le schéma pour PostgreSQL
- **AND** CAB MUST conserver le reçu antérieur sans rejouer d’effet sur l’hôte
- **AND** CAB MUST refuser le renouvellement après une édition TED, une qualification ou une bascule, ou si la cible ou la preuve divergent.

#### Scenario: Monter le candidat renouvelé dans l’atelier du RUN

- **GIVEN** CAB a créé un candidat de renouvellement sous un nom attesté dans l’atelier privé du RUN
- **WHEN** la recette du prévol demande ce candidat
- **THEN** CAB MUST le monter en lecture seule comme le candidat initial
- **AND** CAB MUST refuser un chemin non canonique, un lien symbolique ou un répertoire au nom différent dans ce périmètre.
