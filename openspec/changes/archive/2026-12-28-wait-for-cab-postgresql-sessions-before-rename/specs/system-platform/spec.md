## MODIFIED Requirements

### Requirement: Compte PostgreSQL unique pour CAB

CAB MUST utiliser `cab` comme unique rôle de connexion PostgreSQL pour son service, les migrations Django, ses sauvegardes et Electric. Ce rôle MUST posséder la base CAB et ses objets applicatifs et de réplication, avec l’attribut `REPLICATION` requis par Electric. L’administration MUST présenter uniquement l’identifiant commun et son mot de passe pour les connexions PostgreSQL de CAB.

#### Scenario: Installation neuve

- **WHEN** l’administrateur initialise CAB
- **THEN** CAB, Django, la sauvegarde logique et Electric utilisent `cab` avec le même mot de passe PostgreSQL
- **AND** les anciens noms de rôles requis pour les migrations historiques ne permettent ni connexion ni réplication

#### Scenario: Mise à niveau d’une installation à rôles distincts

- **WHEN** l’installateur configure le paquet sur une base CAB existante avec ses comptes historiques
- **THEN** il conserve le mot de passe applicatif existant et lui transfère la propriété des objets CAB
- **AND** les anciens comptes CAB perdent la connexion et la réplication
- **AND** les données, le slot valide et le périmètre de la publication sont préservés
- **AND** une reprise converge vers le même état

#### Scenario: Renommer le compte applicatif d’une installation déjà unifiée

- **WHEN** la mise à niveau Debian trouve le rôle `cab_app` propriétaire de la base et aucun rôle `cab`
- **THEN** l’installateur renomme le rôle en `cab` en préservant son identité, ses droits, ses données, sa publication et son slot Electric
- **AND** CAB reprend ses connexions, migrations, sauvegardes et abonnements avec `cab`

#### Scenario: Reprendre une mise à niveau interrompue après le renommage

- **WHEN** PostgreSQL a déjà validé le renommage et la configuration désigne encore `cab_app`
- **THEN** l’installateur vérifie le rôle `cab` et finalise uniquement la configuration

#### Scenario: Refuser une collision de rôles

- **WHEN** un rôle `cab` existe déjà en plus de `cab_app`
- **THEN** l’installateur refuse la conversion et conserve les rôles, leurs objets et le slot

#### Scenario: Fermer une connexion résiduelle avant le renommage

- **WHEN** une connexion à un ancien rôle CAB est encore visible au début du renommage et se ferme dans les trente secondes
- **THEN** l’installateur attend sa fermeture et reprend le renommage dans le paramétrage Debian en cours
- **AND** Electric reprend le slot valide et CAB revient à READY

#### Scenario: Refuser le renommage avec une connexion persistante

- **WHEN** une connexion à un ancien rôle CAB est encore visible à la fin de l’attente de trente secondes
- **THEN** l’installateur refuse le renommage avec le diagnostic `postgres-cab-legacy-account-in-use`
- **AND** la connexion, les rôles, les données, le slot et le reçu initial sont préservés
- **AND** le paramétrage peut reprendre après fermeture de la connexion
