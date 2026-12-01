## ADDED Requirements

### Requirement: Purge confirmée des actions en corbeille

CAB MUST proposer dans la Corbeille une suppression définitive pour chaque prompt ou mandat de statut Delete. Le dialogue de confirmation MUST présenter l’identité et les éléments à supprimer. CAB MUST exiger une confirmation administrateur liée à l’état courant de ces éléments avant toute purge.

#### Scenario: Supprimer définitivement un prompt ou un mandat

- **WHEN** l’administrateur confirme l’aperçu d’une action en corbeille
- **THEN** CAB supprime l’entrée PostgreSQL et les fichiers Markdown et d’index propres à l’action
- **AND** CAB supprime les éléments Codex dont la propriété exclusive est prouvée, en préservant les composants partagés et les révisions de RUN
- **AND** la ligne disparaît de la Corbeille et le lien de détail ne résout plus l’action

#### Scenario: Annulation ou aperçu périmé

- **WHEN** l’administrateur annule ou l’inventaire a changé avant la confirmation
- **THEN** la demande de purge n’a aucun effet sur les éléments de l’action
- **AND** une confirmation ultérieure exige un aperçu courant

#### Scenario: Reprendre une purge interrompue

- **WHEN** la purge est interrompue après le retrait d’une partie des éléments
- **THEN** CAB conserve l’identité de corbeille jusqu’à la fin du nettoyage
- **AND** une nouvelle prévisualisation permet de terminer la purge des éléments restants

### Requirement: Cycle des intégrations exclusives des mandats

CAB MUST enregistrer les installations dédiées par compte déclaré. CAB MUST
vérifier le retrait des installations lors de la désactivation, puis leur
réinstallation lors de la réactivation. CAB MUST vérifier l’absence de ces
installations avant la purge et signaler les conflits en préservant les
éléments partagés ou modifiés.

#### Scenario: Désactiver puis réactiver un mandat

- **WHEN** un administrateur désactive puis réactive un mandat doté d’intégrations dédiées
- **THEN** CAB vérifie le retrait puis la réinstallation dans les comptes déclarés compatibles
- **AND** CAB ne publie la réussite d’une réconciliation qu’après vérification de l’état

### Requirement: Protection des mandats système

CAB, CABD, CABU, CCAB et PROMPT MUST rester protégés contre la désactivation,
la mise en corbeille et la purge. La protection MUST s’appliquer dans l’API,
et l’interface MUST masquer les commandes interdites.

#### Scenario: Protéger un mandat système dans tous les états

- **WHEN** un administrateur demande une désactivation, une mise en corbeille ou une purge pour un mandat système
- **THEN** CAB refuse la demande sans effet et conserve l’accès à la restauration ou à la réactivation selon son état

### Requirement: Trio d’intégration de chaque mandat

Chaque mandat MUST être associé à un Markdown, une commande, un skill et un
plugin. CAB MUST réutiliser les composants déclarés du corpus livré et
générer le trio propre aux autres mandats avec une identité stable. PROMPT
MUST figurer parmi les mandats système, avec son propre Markdown et son
trio de distribution existant.

#### Scenario: Créer ou réconcilier un mandat

- **WHEN** un mandat est créé ou qu’un mandat existant est réconcilié
- **THEN** CAB associe son Markdown à son trio déclaré ou généré
- **AND** CAB connaît l’état d’installation sur les comptes Codex compatibles déclarés
