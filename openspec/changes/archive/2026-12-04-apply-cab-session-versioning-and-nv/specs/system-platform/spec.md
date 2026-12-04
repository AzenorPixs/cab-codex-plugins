## MODIFIED Requirements

### Requirement: Politique de version de projet

CAB MUST définir `PROJECT_VERSION_POLICY` de 1 à 7 dans `project.env`, source
de vérité, et projeter cette valeur dans PostgreSQL. Pour un champ absent,
CAB MUST déduire le nombre de composantes de la version valide ou utiliser 3
lorsqu’aucune version n’existe. Une incohérence MUST être visible. CAB MUST
calculer la candidate en ajoutant une unité à la position choisie et en
remettant à zéro toutes les composantes à droite de cette position.

#### Scenario: Projet existant
- **WHEN** CAB observe une version 3.8.4.2 avec une politique absente
- **THEN** CAB écrit la politique 4 et la projette dans PostgreSQL.

#### Scenario: Incrément suivi d’une composante
- **WHEN** la deuxième composante de 2.9.4.7 est sélectionnée
- **THEN** CAB propose 2.10.0.0 sans mutation du projet.

#### Scenario: Choix de la composante
- **WHEN** le codeur consulte la politique avant de sélectionner une composante
- **THEN** CAB expose les composantes suivantes dans cet ordre :

| Politique | Composantes dans l’ordre |
| --- | --- |
| 1 | Version du projet, modifications comprises |
| 2 | Version du projet, modification de toute nature |
| 3 | Version du projet, ajout ou modification de fonctionnalité, correctif |
| 4 | Version du projet, ajout de fonctionnalité, modification de fonctionnalité, correctif |
| 5 | Majeure, mineure, ajout de fonctionnalité, modification de fonctionnalité, correctif |
| 6 | Majeure, mineure, ajout de fonctionnalité, modification majeure de fonctionnalité, modification mineure de fonctionnalité, correctif |
| 7 | Majeure, mineure, ajout de fonctionnalité, modification majeure de fonctionnalité, modification mineure de fonctionnalité, correctif majeur, correctif mineur |

### Requirement: Autorité de sélection de version

Le codeur MUST choisir la composante selon la spécification et la politique.
En direct le codeur déclare le numéro. En piloté l’orchestrateur MUST déclarer
le numéro choisi par le codeur et CAB MUST refuser un numéro différent.
Un numéro valide imposé par le développeur MUST primer et CAB MUST refuser
toute autre proposition ou sélection.

#### Scenario: Livraison directe sans numéro fourni
- **WHEN** le codeur a accusé réception du skill et déclare une version admissible
- **THEN** CAB enregistre le numéro, le choix du codeur et l’identité du déclarant.

#### Scenario: Livraison pilotée
- **WHEN** l’orchestrateur a accusé réception du skill et déclare le numéro choisi par le codeur
- **THEN** CAB enregistre les deux identités et la livraison exige le numéro déclaré.

## ADDED Requirements

### Requirement: Versionnage du RUN selon les mandats

CAB MUST versionner par défaut toute session de codage. NV MUST conserver le
numéro courant à l’étape Versionning, bloquer les changements de version et de
tag et permettre un commit local explicitement autorisé. CICD et CICDF MUST
neutraliser NV dans le même RUN. Le choix valide du développeur MUST primer.

#### Scenario: RUN NV avec commit autorisé
- **WHEN** la version courante est 2.9.4.7 et que NV est le seul mandat qui traite du versionnage
- **THEN** l’étape Versionning consigne la conservation de 2.9.4.7 et le commit autorisé laisse le numéro et les tags intacts.

#### Scenario: Mandat de livraison et NV
- **WHEN** NV est associé à CICD ou CICDF
- **THEN** CAB applique le parcours de versionnage du mandat de livraison et les contrôles de sélection usuels.


#### Scenario: Projet sans version initiale
- **WHEN** la session porte NV et que le projet ne possède aucun numéro
- **THEN** CAB conserve cet état et permet un commit local explicitement autorisé sans tag.
