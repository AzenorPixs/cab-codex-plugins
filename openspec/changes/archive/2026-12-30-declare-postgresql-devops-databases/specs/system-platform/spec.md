## MODIFIED Requirements

### Requirement: Génération du modèle DEVOPS.md

CAB MUST générer le modèle DEVOPS.md version 0.9 dans son dossier de modèles d’exécution, au démarrage si nécessaire et au moins une fois par jour de service avec échéance aléatoire et rattrapage. La fiche MUST proposer « Régénérer » aux administrateurs à côté d’« Ouvrir DEVOPS.md ». Le portail MUST servir le dernier document produit avec succès.

#### Scenario: Inventorier l’environnement

- **WHEN** la génération démarre automatiquement ou sur demande d’un administrateur
- **THEN** CAB collecte la provenance, le système, le matériel, les logiciels, les langages, les dépendances, les références de prompts et les navigateurs selon les méthodes DIU adaptées au contexte CAB
- **AND** CAB utilise les chemins et les identités POSIX d’DevOps → Projets, signale les observations indisponibles et garde les sondes bornées, sans installation ni divulgation de secrets

#### Scenario: Converger après une génération

- **WHEN** le document est généré avec succès
- **THEN** CAB publie son contenu complet et recalcule le SHA-256 à partir des octets servis
- **AND** la version, la révision, les compteurs et l’horodatage sont persistés et diffusés au tableau via Electric

#### Scenario: Confirmer et actualiser après une régénération manuelle

- **WHEN** la régénération manuelle réussit et le tableau est ouvert dans un autre onglet
- **THEN** la fiche affiche une confirmation accessible
- **AND** le tableau affiche le SHA-256 du nouveau document sans rechargement, y compris si son onglet est en arrière-plan

#### Scenario: Génération interrompue ou refusée

- **WHEN** la collecte ou l’écriture échoue, ou la commande est demandée sans les droits requis
- **THEN** CAB signale l’échec ou refuse la commande et conserve le dernier document valide
- **AND** une réconciliation reprend la projection en cas d’interruption après écriture

#### Scenario: Détecter la plateforme et rendre le relevé générique
- **WHEN** CAB démarre
- **THEN** CAB MUST détecter et conserver le contexte hôte et distinguer un résultat none d’un résultat indisponible
- **AND** le modèle MUST afficher les règles de lecture de project.env, le périmètre du relevé et les sections Matériels, Logiciels, Langages, Outils de spécification et Prompts selon la hiérarchie validée

#### Scenario: Sonder le TPM dans les trois environnements
- **WHEN** le modèle est généré
- **THEN** CAB MUST distinguer le résultat TPM de l’hôte, d’un conteneur Docker local et du conteneur LXC configuré
- **AND** les sondes MUST être bornées et restituer leurs ressources
- **AND** la rubrique Docker MUST être présente quand Docker est détecté sur l’hôte, et la rubrique LXC quand son accès est configuré dans Administration → DevOps

#### Scenario: Déclencher la régénération sur création d’une base Devops

- **WHEN** une base est créée avec Devops coché ou l’inventaire est modifié par désactivation, activation ou suppression d’une base marquée
- **THEN** CAB régénère automatiquement le DEVOPS.md général avec l’inventaire actualisé, en ajoutant ou retirant la base concernée
- **AND** la publication du modèle général déclenche ensuite la régénération du DEVOPS.md de chaque projet admissible avec la nouvelle référence
- **AND** une base créée sans la case cochée ne déclenche pas cette régénération

#### Scenario: Présenter les bases déclarées par instance PostgreSQL

- **WHEN** CAB génère le modèle général
- **THEN** la section PostgreSQL Serveur présente les bases connectables dont le drapeau Devops est actif et dont l’instance est en ligne
- **AND** elle indique la version et l’adresse observées ainsi que les cinq noms de variables par base
- **AND** elle regroupe les bases par instance et insère une ligne vide entre les groupes de deux instances
- **AND** la section est omise lorsque l’inventaire est vide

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

#### Scenario: Spécialiser les sections PostgreSQL pour le projet

- **WHEN** CAB reconstruit un DEVOPS.md de projet
- **THEN** il reprend la section PostgreSQL Client et le rendu des serveurs Devops seulement si la liste PROJECT_DB contient PostgreSQL
- **AND** il conserve la provenance des variables du projet dans la section PostgreSQL Serveur
- **AND** il retire les sections PostgreSQL Client et PostgreSQL Serveur quand PostgreSQL est absent de PROJECT_DB

### Requirement: Paramètres DevOps des bancs et des bases de test

CAB MUST proposer aux administrateurs les paramètres LXC de test dans Administration → DevOps et les déclarations de bases dans DevOps → Base de données. CAB MUST protéger les secrets et effectuer les mises à jour de project.env sous l’identité du projet.

#### Scenario: Appliquer les valeurs configurées

- **WHEN** un projet est créé, rattaché ou réconcilié
- **THEN** CAB ajoute les paramètres LXC configurés et manquants
- **AND** CAB ajoute les variables de chaque base déclarée Devops uniquement si PROJECT_DB contient PostgreSQL
- **AND** les noms suivent les familles PG_HOST, PG_PORT, PG_DATABASE, PG_USERNAME et PG_PASSWORD avec le suffixe `_<INSTANCE>_<BASE>` en majuscules compatible avec une affectation
- **AND** CAB crée l’en-tête `# PostgreSQL de tests` à la suite d’une ligne vide avant les nouvelles variables ou réutilise cet en-tête quand il existe
- **AND** CAB regroupe les variables de cette destination sous cet en-tête, y compris les clés déjà présentes ailleurs dans le fichier
- **AND** CAB conserve les anciennes clés génériques et les autres affectations, même si elles identifient une destination différente

#### Scenario: Renseigner les accès à une base déclarée Devops

- **WHEN** CAB possède un identifiant et un mot de passe enregistrés pour l’OID et le nom de la base déclarée Devops
- **THEN** CAB renseigne les champs d’authentification manquants ou vides de cette destination dans le project.env privé du projet
- **AND** CAB conserve les valeurs non vides et empêche la copie d’un accès vers un hôte, un port, une base ou un utilisateur différent
- **AND** si aucun accès n’est enregistré, les champs d’authentification manquants de la destination restent vides

#### Scenario: Décrire les provenances

- **WHEN** un modèle ou un relevé de projet décrit un banc ou une connexion
- **THEN** CAB affiche la provenance et les noms de variables applicables et garde les valeurs d’authentification hors du document et des projections publiques
