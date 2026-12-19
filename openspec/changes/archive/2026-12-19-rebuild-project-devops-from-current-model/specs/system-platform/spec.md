## MODIFIED Requirements

### Requirement: Copies documentaires des projets

CAB MUST reconstruire DEVOPS.md sous l’identité du projet, en prenant le modèle général courant puis en l’enrichissant avec les données propres au projet. La génération n’ajoute ni Notes locales, ni historique, ni sauvegarde. Les squelettes BUILD.md, DEVELOPMENT_MAP.md, PROJECT.md, README.md et TECHNICAL.md MUST rester sans version de modèle. Une écriture prise en charge par CAB de ces squelettes édités MUST inscrire PROJECT_VERSION lorsqu’il est disponible.

#### Scenario: Copier le relevé manquant

- **WHEN** un projet admissible ne possède pas de fichier DEVOPS.md et que le modèle validé est disponible
- **THEN** CAB crée atomiquement le relevé personnalisé
- **AND** CAB conserve le SHA-256 de son résultat dans la table PostgreSQL des projets et le SHA-256 exact du modèle utilisé

#### Scenario: Éditer un document de projet

- **WHEN** un document issu d’un des cinq squelettes est édité dans le projet par un parcours CAB et que sa version de projet est valide
- **THEN** le document édité porte cette version et le squelette fourni reste sans version

#### Scenario: Utiliser une référence et inventorier le projet

- **WHEN** le modèle DEVOPS.md générique ou une entrée des inventaires locaux change
- **THEN** CAB régénère sans intervention les relevés des projets concernés
- **AND** CAB analyse les manifestes, verrous et métadonnées locales JavaScript et Python sous l’identité du projet
- **AND** le modèle générique documente les entrées de ces inventaires
- **AND** CAB génère uniquement le modèle courant enrichi par ses collecteurs

#### Scenario: Détecter une modification locale ou externe de DEVOPS.md

- **WHEN** un éditeur ou un outil externe, tel que DIU, modifie le DEVOPS.md d’un projet
- **THEN** CAB compare l’empreinte sur disque à la dernière empreinte qu’il a écrite et stockée dans la table PostgreSQL des projets
- **AND** CAB régénère le relevé sur l’événement avec contrôle de concurrence et remplacement atomique en cas de succès
- **AND** CAB enregistre l’empreinte du résultat, la diffuse via Electric et évite une nouvelle régénération sur son propre événement

#### Scenario: Comparer la référence sans écraser un relevé

- **WHEN** la fiche du projet est consultée pendant la réconciliation
- **THEN** CAB expose son empreinte et la référence générique effectivement utilisée
- **AND** la consultation conserve le fichier courant jusqu’à un remplacement vérifié

#### Scenario: Restaurer la hiérarchie d’un relevé existant

- **WHEN** CAB crée un relevé ou réconcilie un relevé historique ou en mode inventory
- **THEN** le relevé reprend la hiérarchie complète du modèle générique et insère les inventaires JavaScript et Python sous leurs rubriques parentes
- **AND** CAB remplace aussi les relevés qui contiennent Notes locales, même si les empreintes antérieures étaient cohérentes
- **AND** une modification concurrente ou un échec du générateur laisse le fichier courant en place
- **AND** une réconciliation suivante évite une nouvelle écriture si le document et son empreinte sont déjà à jour

#### Scenario: Insérer les observations de compilation Python

- **WHEN** le collecteur de compilation retourne son titre historique et les observations d’outils
- **THEN** CAB insère les observations dans Langages → Python → Outils de compilation et conserve ce titre de rubrique unique
- **AND** CAB reprend un bloc existant affecté même si son modèle de référence est inchangé
- **AND** CAB publie l’empreinte du résultat sous la même règle de génération neuve

#### Scenario: Régénérer manuellement depuis le modèle courant

- **WHEN** un administrateur demande la régénération avec l’empreinte actuelle
- **THEN** CAB construit et publie un document neuf avec le même générateur que la reprise automatique
- **AND** CAB rejette une demande fondée sur une empreinte dépassée
