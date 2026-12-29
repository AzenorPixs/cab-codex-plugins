## MODIFIED Requirements

### Requirement: Bases et utilisateurs d’une instance PostgreSQL

La fiche du cluster MUST avoir pour titre Base de données et afficher une ligne par base dans le tableau Nom, Utilisateur(s), Chemin, Taille, Devops et Actions. Chemin MUST indiquer les chemins propres à la base dans ses tablespaces. Taille MUST indiquer sa taille mesurée. Sur le cluster utilisé par CAB, les bases et les utilisateurs MUST être présentés en lecture seule.

#### Scenario: Consulter deux bases du même cluster

- **WHEN** le cluster héberge plusieurs bases ou une base utilise un tablespace distinct
- **THEN** chaque ligne affiche ses propres chemins et sa propre taille

#### Scenario: Gérer les droits d’une base

- **WHEN** un administrateur ouvre Éditer sur une base ordinaire d’un cluster modifiable
- **THEN** l’Overview affiche les droits directs et hérités et permet l’octroi ou la révocation des droits modifiables sur cette base
- **AND** la révocation préserve le rôle PostgreSQL et ses droits sur les autres bases

#### Scenario: Autoriser une base pour les tests DevOps

- **WHEN** un administrateur ouvre Éditer sur une base ordinaire d’un cluster modifiable
- **THEN** l’Overview permet d’enregistrer le drapeau Devops de cette base
- **AND** le tableau affiche une coche verte avec un libellé accessible lorsque le drapeau est actif et un tiret blanc dans le cas contraire
- **AND** une base sans drapeau enregistré est considérée comme inactive

#### Scenario: Éditer un utilisateur

- **WHEN** un administrateur active un utilisateur dans la colonne Utilisateur(s) ou dans l’Overview d’édition d’un cluster modifiable
- **THEN** CAB affiche son identifiant et permet de modifier l’identifiant ou de remplacer le mot de passe du rôle
- **AND** le renommage conserve les droits, le champ du nouveau mot de passe est vide et masqué et l’Overview indique la portée sur l’instance
- **AND** CAB exclut le mot de passe des réponses, de sa projection et de ses traces

#### Scenario: Supprimer une base ordinaire

- **WHEN** un administrateur confirme la suppression d’une base ordinaire dans un Overview identifiant la base et son instance
- **THEN** CAB vérifie l’identité de la base avant de la supprimer et actualise le tableau après succès
- **AND** une annulation ou un refus de PostgreSQL conserve la base

#### Scenario: Protéger les bases de maintenance ou utilisées par CAB

- **WHEN** le tableau présente une base du cluster utilisé par CAB, la base postgres ou une base modèle PostgreSQL
- **THEN** la corbeille grisée est désactivée et indique que la base est protégée
- **AND** l’API MUST refuser la suppression avant toute opération destructive
