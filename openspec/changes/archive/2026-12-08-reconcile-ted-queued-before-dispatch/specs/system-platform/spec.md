## ADDED Requirements

### Requirement: Reçu du prévol TED en file

CAB MUST vérifier la réservation effective du passage avant le lancement d’une opération TED et reconnaître sa clé de déploiement corrélée. Si une opération encore en file est refusée parce que cette réservation a expiré ou ne couvre plus la demande, CAB MUST enregistrer un échec de prévol lié à son identité initiale et sans effet lancé. Une opération déjà déclenchée ou incertaine reste protégée par son propre reçu.

#### Scenario: Réservation TED encore valide

- **WHEN** la clé TED correspond au déploiement vérifié et à une réservation active du passage
- **THEN** le prévol du worker reconnaît la ressource et conserve les contrôles d’identité et d’exclusivité

#### Scenario: Réservation TED expirée avant lancement

- **WHEN** le worker traite une opération TED encore en attente et dont la réservation du passage est expirée
- **THEN** CAB enregistre un reçu terminal d’échec de prévol avec les identifiants et l’empreinte de la demande d’origine
- **AND** CAB ne lance pas cette commande et ne comptabilise aucune validation réussie

#### Scenario: Effet déjà lancé ou incertain

- **WHEN** une commande TED a été lancée ou que son résultat reste incertain
- **THEN** le parcours de refus avant lancement ne remplace ni son état, ni son reçu, ni ses protections

### Requirement: Reprise TED sous NV après mise à jour commune

CAB MUST permettre la reprise avant qualification d’un déploiement TED actif sous NV si l’hôte et les sources ont reçu la même version supérieure et que les empreintes des fichiers candidats sont intactes. CAB MUST vérifier l’ancienne empreinte et la conservation de la version courante. Un candidat de paquet dépendant de l’ancienne version suit son prévol complet.

#### Scenario: Nouvel état commun attesté

- **WHEN** la version de l’hôte et des sources est désormais la même et a été attestée par le RUN sous NV
- **THEN** CAB réconcilie la version du candidat TED actif en conservant les fichiers et leurs empreintes
- **AND** les contrôles du RUN doivent porter sur la nouvelle empreinte

#### Scenario: Source, version ou candidat divergent

- **WHEN** l’une de ces preuves manque ou que les fichiers candidats ont divergé
- **THEN** CAB conserve le candidat initial et refuse la reprise de version
