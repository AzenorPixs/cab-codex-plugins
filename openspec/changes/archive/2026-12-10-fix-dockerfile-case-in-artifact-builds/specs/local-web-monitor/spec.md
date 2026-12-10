## ADDED Requirements

### Requirement: Sélection du Dockerfile dans la Fabrique

CAB MUST sélectionner à la racine `dockerfile` s'il est présent et `Dockerfile` si seul ce dernier est présent. CAB MUST utiliser pour `--file` le fichier sélectionné et contrôlé par le constructeur commun.

#### Scenario: Nom historique prioritaire

- **WHEN** la racine contient `dockerfile`, seul ou avec `Dockerfile`
- **THEN** CAB contrôle et utilise `dockerfile`

#### Scenario: Dockerfile seul

- **WHEN** la racine contient uniquement `Dockerfile` parmi les deux noms admis
- **THEN** CAB contrôle et utilise `Dockerfile`

#### Scenario: Fichier prioritaire inadmissible

- **WHEN** `dockerfile` est présent et échoue au contrôle d’admissibilité
- **THEN** CAB remonte le refus et ne tente pas `Dockerfile`

#### Scenario: Aucun Dockerfile

- **WHEN** les deux noms sont absents à la racine
- **THEN** la Fabrique indique les deux noms attendus et Docker n’est pas lancé
