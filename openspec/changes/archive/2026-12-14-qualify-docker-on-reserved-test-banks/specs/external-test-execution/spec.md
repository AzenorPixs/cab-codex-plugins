## ADDED Requirements

### Requirement: Qualification Docker sur un banc réservé

CAB MUST admettre une qualification Docker explicitement autorisée uniquement sur un banc réservé au RUN et à la tentative. L’identité, le transport, l’endpoint et la plateforme MUST provenir du profil autorisé du banc. CAB MUST prendre en charge un socket Unix de moteur dédié ou partagé explicitement déclaré et un runner distant authentifié. L’atelier standard MUST conserver son isolation.

#### Scenario: Qualification sur une cible déclarée

- **WHEN** la qualification est autorisée et le bail de la tentative est actif sur un banc Unix ou SSH déclaré
- **THEN** CAB construit l’image depuis les sources en lecture seule à la révision prévue
- **AND** le banc démarre un conteneur temporaire et exécute la sonde applicative authentifiée

#### Scenario: Atelier standard ou contrôle sans bail

- **WHEN** un atelier ordinaire ou un RUN sans autorisation ou sans réservation demande l’accès au moteur
- **THEN** le moteur reste inaccessible et toute demande de qualification échoue avant dispatch

### Requirement: Exclusivité Docker entre les sessions CAB

En mode partagé, seul le service CAB MUST utiliser le socket pour la recette déclarée et MUST cibler les seules ressources temporaires de la tentative. L’accès au même moteur MUST être exclusif entre les sessions CAB qui construisent, qualifient ou publient. La réservation MUST s’appliquer aux bancs Unix et SSH.

#### Scenario: Accès simultané au même moteur

- **WHEN** une autre session CAB détient déjà le moteur, même à travers un autre profil
- **THEN** CAB refuse la seconde exécution avant effet et conserve le bail du propriétaire

### Requirement: Reçu et restitution de la tentative Docker

CAB MUST attester l’identité du RUN, de la tentative, de la révision source et du banc, le résultat réel et l’état du nettoyage. CAB MUST journaliser un diagnostic sans secret pour une cible indisponible. Le nettoyage MUST vérifier la suppression des ressources de la tentative avant restitution du bail, y compris si le démarrage ou la sonde échoue. Une preuve absente ou indéterminée MUST préserver la protection du bail et entraîner la consultation du reçu existant sans rejeu.

#### Scenario: Échec de la sonde après création

- **WHEN** la sonde applicative échoue après création du conteneur
- **THEN** le reçu conserve l’échec et CAB vérifie le retrait des ressources avant de restituer le bail

#### Scenario: Indisponibilité du banc ou révision divergente

- **WHEN** le banc est inaccessible ou la révision de la tentative diverge
- **THEN** le reçu indique la cause observée et aucun succès de qualification n’est accepté
