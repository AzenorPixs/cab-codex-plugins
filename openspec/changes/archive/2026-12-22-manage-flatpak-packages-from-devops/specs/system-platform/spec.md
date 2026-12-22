## ADDED Requirements

### Requirement: Catalogue autonome des applications Flatpak

CAB MUST conserver un catalogue Flatpak en PostgreSQL et permettre sa consultation authentifiée sur la page Flatpak existante. Le catalogue MUST préconfigurer NotepadNext et Postman depuis le remote système Flathub sur la branche stable. L'inventaire système reste consultable.

#### Scenario: Consulter les applications gérées

- **WHEN** l'utilisateur ouvre la page Flatpak
- **THEN** CAB affiche application, identifiant, versions locale et Flathub, état, horodatage et actions, avec recherche, pagination et fiche de détail
- **AND** CAB distingue absence, indisponibilité et dernière observation conservée

#### Scenario: Identifier une mise à jour

- **WHEN** une révision Flathub diffère de la révision installée de la référence gérée
- **THEN** CAB présente la mise à jour même si le libellé de version est identique

### Requirement: Opérations confirmées sur les applications Flatpak

CAB MUST soumettre les installations, mises à jour et désinstallations confirmées par un administrateur au moteur Flatpak système. CAB MUST limiter la commande à la référence configurée, vérifier son état avant et après l'action et conserver un reçu.

#### Scenario: Installer ou désinstaller avec préservation des données

- **WHEN** l'administrateur confirme l'installation ou la désinstallation d'une des applications gérées
- **THEN** CAB vérifie le client Flatpak et la provenance, applique l'opération ciblée si nécessaire, puis relève le résultat
- **AND** CAB préserve les données utilisateur, les remotes et les autres applications

#### Scenario: Demande répétée ou état concurrent

- **WHEN** une demande est répétée ou que l'état a changé depuis la confirmation
- **THEN** CAB réutilise le reçu, constate que l'état souhaité est déjà atteint ou demande une nouvelle confirmation sans rejouer un effet incertain

#### Scenario: Prérequis absent ou lecture en échec

- **WHEN** CAB ne peut pas vérifier l'état requis pour l'opération
- **THEN** CAB conserve les dernières observations réussies, indique le diagnostic et ne lance pas l'opération
