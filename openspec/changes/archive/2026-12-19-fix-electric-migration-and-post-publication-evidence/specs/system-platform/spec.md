## ADDED Requirements

### Requirement: Séparer les migrations PostgreSQL de l’inscription dans Electric

CAB MUST appliquer le schéma avec le rôle de migration et réconcilier la publication Electric avec l’autorité de l’installateur. Une reprise MUST conserver les données et pouvoir inscrire une projection dont la migration est déjà appliquée.

#### Scenario: Mettre à niveau une installation avec des rôles distincts

- **WHEN** la projection est créée par un migrateur qui ne possède pas la publication
- **THEN** la migration applique le schéma et l’installateur inscrit la projection avec son autorité habituelle
- **AND** répéter l’inscription retrouve la même table sans recréer la publication ni supprimer les données
