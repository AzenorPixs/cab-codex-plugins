## MODIFIED Requirements

### Requirement: Reprise du slot de réplication Electric pendant les mises à jour Debian

CAB SHALL configurer les messages PostgreSQL en locale C pour `cab` dans la base CAB lors de l’amorçage et avant le redémarrage après mise à niveau Debian. CAB SHALL examiner le slot Electric existant avant le redémarrage et préserver le stockage des abonnements sans suppression automatique pour résoudre une collision.

#### Scenario: Slot persistant valide avant redémarrage
- **WHEN** une mise à niveau Debian redémarre Electric avec son slot persistant valide dans une base PostgreSQL localisée
- **THEN** Electric reprend le slot et l’abonnement reçoit les changements conservés pendant l’arrêt
- **AND** CAB redevient READY et la configuration Debian se termine

#### Scenario: Slot absent
- **WHEN** le slot Electric est absent au redémarrage après la mise à niveau
- **THEN** Electric crée le slot et resynchronise les abonnements dont la position n’est plus valide
- **AND** CAB redevient READY et la configuration Debian se termine

#### Scenario: Slot incompatible ou invalidé
- **WHEN** le slot de même nom est incompatible avec Electric ou invalidé
- **THEN** CAB bloque la finalisation avec un diagnostic et préserve le slot et le stockage pour examen

### Requirement: Séparer les migrations PostgreSQL de l’inscription dans Electric

CAB MUST appliquer le schéma avec `cab` avant la réconciliation de la publication Electric par l’installateur. Une reprise MUST conserver les données et pouvoir inscrire une projection dont la migration est déjà appliquée.

#### Scenario: Mettre à niveau une installation avec des rôles distincts

- **WHEN** l’installation historique à rôles distincts a été convertie et la migration a créé la projection
- **THEN** l’installateur inscrit la projection après validation du schéma
- **AND** répéter l’inscription retrouve la même table sans recréer la publication ni supprimer les données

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
