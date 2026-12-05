## ADDED Requirements

### Requirement: Profil TED pour le runtime Python du paquet CAB

Pour le projet CAB et la racine officielle du paquet, CAB MUST reconnaître le
manifeste officiel comme marqueur et comparer la version des sources à la
version installée. Les correspondances MUST porter sur les chemins cadrés
du runtime Python. CAB MUST vérifier le payload avant de préparer une copie
privée éditable sous l’identité du codeur.

#### Scenario: Paquet système en lecture seule

- **WHEN** la version du projet concorde et les modules cadrés correspondent au payload vérifié
- **THEN** TED admet le déploiement et réserve sa copie de travail sans modifier les permissions ni les fichiers installés

#### Scenario: Dérive du runtime de qualification

- **WHEN** le manifeste, le payload du paquet ou une partie de la copie diverge de l’état attesté
- **THEN** CAB refuse la poursuite et préserve le paquet installé

#### Scenario: Qualification et restitution de la copie

- **WHEN** le codeur qualifie une modification dans la copie privée
- **THEN** le test lit la copie en lecture seule et CAB lie le report à la preuve de cette révision et aux réservations source
- **AND** le nettoyage restitue l’atelier en préservant les empreintes utilisables à la clôture

#### Scenario: Version publiée et installation

- **WHEN** la source reportée a une nouvelle version publiée
- **THEN** la version effective du paquet reste celle attestée par son manifeste jusqu’à l’installation autorisée
- **AND** la vérification sur le paquet activé compare de nouveau la version et le payload installés
