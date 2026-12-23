## ADDED Requirements

### Requirement: Commandes des moteurs sur l’accueil Paquets

Chaque bloc de la page Paquets MUST présenter à droite de son titre deux icônes accessibles aux administrateurs pour actualiser et mettre à jour le catalogue du moteur.

#### Scenario: Actualiser les paquets gérés depuis un bloc

- **WHEN** un administrateur choisit Actualiser dans le bloc APT, GitHub ou Flatpak
- **THEN** CAB MUST déclencher l’actualisation groupée du catalogue de ce seul moteur et présenter les mêmes états que sur la page du catalogue

#### Scenario: Ouvrir la mise à jour groupée depuis un bloc

- **WHEN** un administrateur choisit Mise à jour dans le bloc d’un moteur qui a des paquets installés, gérés et éligibles
- **THEN** CAB MUST ouvrir le même Overview de confirmation et de résultat que la page de ce moteur

#### Scenario: Présenter les actions selon les droits et la disponibilité

- **WHEN** aucun paquet installé et géré par CAB n’est éligible sur un moteur
- **THEN** l’icône Mise à jour MUST rester visible et désactivée pour un administrateur

#### Scenario: Consulter les blocs sans droit d’administration

- **WHEN** un utilisateur authentifié sans droit d’administration consulte les blocs
- **THEN** les deux icônes MUST être absentes
