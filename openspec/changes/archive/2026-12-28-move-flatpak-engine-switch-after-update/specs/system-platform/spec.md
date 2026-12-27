## MODIFIED Requirements

### Requirement: Cycle de vie du moteur Flatpak système

CAB MUST afficher le même 0/1 à droite du titre du bloc Flatpak et après Mettre à jour dans le catalogue, selon l’état réellement observé sur l’hôte. Seul un administrateur MUST pouvoir confirmer un changement dans un Overview présentant les effets APT et Flatpak. CAB MUST distinguer l’absence, la configuration incomplète et l’observation indisponible. CAB MUST limiter les catalogues à la consultation si le moteur est indisponible, y compris via API, et conserver les derniers relevés.

#### Scenario: Activer le moteur Flatpak

- **WHEN** un administrateur confirme le plan d’activation actuel
- **THEN** CAB installe au besoin le paquet APT flatpak avec ses recommandations et les intégrations disponibles des bureaux détectés
- **AND** le catalogue APT rattache bubblewrap, fuse3 et xdg-dbus-proxy à flatpak
- **AND** CAB assure le dépôt officiel Flathub système actif et affiche 1 après vérification

#### Scenario: Désinstaller le paquet moteur

- **WHEN** un administrateur confirme le plan de désactivation actuel
- **THEN** CAB désinstalle le paquet flatpak et les intégrations dépendantes prévues dans le plan
- **AND** les applications Flatpak, leurs données et dépôts sont conservés
- **AND** CAB n’affiche 0 qu’en accord avec l’état observé

#### Scenario: Changement concurrent ou partiel

- **WHEN** le plan a changé ou un prérequis manque après exécution
- **THEN** CAB expose l’état réel et le reçu, bloque les actions indisponibles et demande une nouvelle confirmation si le plan change

#### Scenario: Consulter et utiliser la bascule depuis le catalogue

- **WHEN** un administrateur ouvre le catalogue Flatpak à 390 ou 1440 pixels
- **THEN** l’ordre des actions est Actualiser, Mettre à jour et interrupteur 0/1 tout à droite
- **AND** l’interrupteur ouvre le même Overview que le bloc Flatpak de la page Paquets
- **AND** le dernier état observé reste affiché pendant la confirmation et la bascule suit le nouveau relevé de l’hôte

#### Scenario: Réactiver le moteur depuis le catalogue en lecture seule

- **WHEN** Flatpak est absent et un administrateur consulte son catalogue
- **THEN** Actualiser et Mettre à jour sont désactivés
- **AND** l’administrateur peut ouvrir l’Overview d’activation depuis le 0/1
