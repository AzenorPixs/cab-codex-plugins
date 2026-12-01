## ADDED Requirements

### Requirement: Écoute TCP paramétrable de CAB

Le service système CAB MUST écouter par défaut sur toutes les interfaces IPv4
et IPv6 disponibles au port TCP 8790, y compris si aucun réglage réseau n’est
présent. Le socket Unix MUST rester utilisable indépendamment de
l’adresse et du port TCP.

#### Scenario: Installation neuve sans réglage réseau
- **WHEN** CAB démarre sans champs d’écoute dans sa configuration
- **THEN** les interfaces réseau disponibles servent CAB sur le port TCP 8790

#### Scenario: Écoute restreinte et port personnalisé
- **WHEN** l’administrateur enregistre une adresse IP et un port valides puis redémarre le service
- **THEN** le serveur écoute sur l’adresse et le port choisis et le socket Unix reste utilisable

### Requirement: Administration de l’écoute TCP de CAB

Dans Serveur Web, un administrateur MUST pouvoir sélectionner toutes les
interfaces ou une adresse IP locale, et un port TCP de 1 à 65535. Les champs
`web_listen_host` et `web_listen_port` MUST être validés et conservés dans
`/etc/cab/cab.json`. Le service MUST indiquer les réglages en attente et les
appliquer à son redémarrage.

#### Scenario: Paramètres modifiés
- **WHEN** l’administrateur enregistre de nouveaux réglages d’écoute
- **THEN** l’administration indique qu’un redémarrage est nécessaire

#### Scenario: Valeur de configuration invalide
- **WHEN** l’administrateur soumet une adresse mal formée ou un port hors limites
- **THEN** la configuration est refusée et la valeur enregistrée est conservée

### Requirement: Accès direct par une adresse IP locale

CAB MUST reconnaître comme hôte HTTP l’adresse IP locale réellement jointe.
L’authentification, les contrôles CSRF et la liste des noms d’hôtes autorisés
MUST rester applicables.

#### Scenario: Accès Web direct par adresse IP
- **WHEN** le navigateur joint CAB sur une adresse IP locale appartenant à l’écoute active
- **THEN** CAB accepte cette adresse comme hôte direct et applique l’authentification et la protection CSRF habituelles
- **AND** les noms DNS continuent de suivre la liste des hôtes autorisés
