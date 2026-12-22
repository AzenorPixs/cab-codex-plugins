## ADDED Requirements

### Requirement: Inscription au catalogue des applications Flatpak

La page Flatpak MUST présenter sous le tableau un formulaire administrateur avec les champs Nom et Nom de l'application sur Flathub. CAB MUST identifier le paquet par son identifiant exact sur le remote système Flathub et vérifier la référence stable compatible avant enregistrement.

#### Scenario: Consulter la page Flatpak

- **WHEN** un administrateur ouvre le catalogue Flatpak
- **THEN** le formulaire d'ajout apparaît sous le tableau à la place du bloc Inventaire Flatpak système

#### Scenario: Ajouter une application de la branche stable

- **WHEN** l'administrateur valide le nom et un identifiant Flathub vérifiable
- **THEN** CAB enregistre l'application dans le catalogue et actualise le tableau
- **AND** l'installation reste une action confirmée distincte

#### Scenario: Refuser un doublon ou une référence indisponible

- **WHEN** l'identifiant est invalide, déjà inscrit ou introuvable sur Flathub, ou que la source est indisponible
- **THEN** CAB indique le résultat et conserve le catalogue existant
