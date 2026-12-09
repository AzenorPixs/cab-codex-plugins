## MODIFIED Requirements

### Requirement: Qualification TED du déploiement local

Avant d'admettre une intervention TED, CAB SHALL établir que le projet est déployé sur l'hôte de la session, que sa version est celle des sources et que le compte effectif a les droits requis sur le périmètre. CAB SHALL identifier la correspondance des fichiers et qualifier leur restauration avant écriture.

#### Scenario: Prérequis manquant

- **WHEN** le déploiement, la version ou les droits ne peuvent pas être établis
- **THEN** CAB SHALL conserver le motif et suspendre le parcours TED. Toute poursuite dans un atelier exige une décision distincte

#### Scenario: Déploiement qualifié

- **WHEN** tous les prérequis sont établis
- **THEN** les modifications et essais TED portent sur le déploiement actif réservé sur l’hôte. CAB SHALL identifier son consommateur et vérifier la révision effectivement chargée

### Requirement: Candidat TED couvrant l’ensemble du projet

Pour les RUN ouverts sous le contrat historique TED, le profil `project-worktree` MUST qualifier le worktree privé préparé par CAB pour le RUN sur l’hôte du codeur. Le candidat MUST fournir toute l’arborescence projet admissible aux essais en lecture seule. Les écritures MUST suivre les réservations CAB et les autorisations du RUN, indépendamment du type de fichier et de sa présence dans une publication.

#### Scenario: Modifier des intégrations et d’autres sources sur l’hôte

- **WHEN** le worktree du RUN est vérifié et des chemins du projet sont cadrés
- **THEN** les commandes, skills, références, plugins, manifestes et autres sources sont accessibles dans le candidat
- **AND** les opérations d’écriture utilisent les chemins réservés, y compris les ajouts et suppressions autorisés

#### Scenario: Protéger les chemins du candidat

- **WHEN** le worktree est absent, substitué ou comporte une modification visible hors cadrage
- **THEN** CAB refuse la qualification de cet état et ne l’atteste pas pour le report

### Requirement: Preuves du candidat TED complet

Pour les RUN ouverts sous le contrat historique TED, CAB MUST rattacher les essais, la revue et le report à la même révision du worktree. Il MUST vérifier les empreintes des écritures avant d’attester le report. Une revue refusée MUST préserver le candidat isolé pour correction. La qualification MUST être réexaminée après toute variation qui affecte la preuve nécessaire à la publication.

#### Scenario: Revoir et reporter les fichiers validés

- **WHEN** les essais réussissent sur la révision du candidat et que les écritures cadrées sont constatées
- **THEN** CAB atteste le report dans le worktree d’écriture du RUN, qui fournit ensuite les sources au parcours Git

#### Scenario: Refuser un résultat périmé

- **WHEN** le candidat diverge après les essais ou la revue
- **THEN** CAB refuse d’utiliser la preuve antérieure pour le report ou la publication et demande une preuve sur la révision courante

#### Scenario: Reprendre une correction après un refus

- **WHEN** la revue refuse le candidat
- **THEN** le worktree reste isolé et les sources communes restent protégées
- **AND** l’autorité du RUN peut reprendre la qualification après correction et contrôle de la révision

### Requirement: Profil TED pour le runtime Python du paquet CAB

Le profil historique du paquet CAB MUST vérifier le manifeste, la version
des sources et les chemins cadrés du payload Python. CAB MUST attester
le contenu de référence avant de préparer la copie privée éditable.
La qualification de cette copie reste liée à son RUN et à sa révision.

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

### Requirement: Profil TED pour le frontend du paquet CAB

Le profil historique de qualification du paquet CAB MUST accepter les
chemins frontend cadrés, seuls ou associés au runtime Python. Le manifeste,
les charges utiles installées et le build Web de référence MUST être
vérifiés. Le build privé MUST être lié à la même révision que le runtime.

#### Scenario: Modification mixte des Incidents

- **WHEN** la version installée correspond aux sources et les chemins cadrés concernent le frontend et l’API des incidents
- **THEN** TED admet une copie privée contenant les deux parties et les essais navigateur utilisent le build et le runtime du même candidat

#### Scenario: Divergence et restauration

- **WHEN** le build ou un fichier de la copie diverge de l’empreinte retenue
- **THEN** CAB refuse la poursuite et préserve le paquet installé
- **AND** la restauration et le report utilisent les preuves du RUN et les réservations applicables

#### Scenario: Mise à niveau du Web installé
- **WHEN** dpkg a extrait les fichiers Web du paquet CAB
- **THEN** CAB vérifie le contenu exact des fichiers déclarés à partir du manifeste, puis active atomiquement cette seule génération avec des répertoires root en 0755 et des fichiers root en 0644
- **AND** CAB refuse de remplacer le Web lorsque le contenu déclaré ne correspond pas au manifeste.

### Requirement: Prévisualisation et état de l’hôte sous TED

Le profil historique de qualification frontend MUST distinguer la
prévisualisation du candidat et le portail installé. L’aperçu MUST être
limité aux utilisateurs autorisés et lié à une recette réussie de la
révision affichée. CABU MUST attester séparément la mise en service générale.

#### Scenario: Rendu d’une recette disponible

- **WHEN** une recette navigateur produit un rendu du candidat courant et CAB en vérifie le reçu
- **THEN** la page de prévisualisation sur l’hôte montre ce rendu et sa version
- **AND** un rendu périmé ou nettoyé cesse d’être servi

#### Scenario: Prévol refusé

- **WHEN** le prévol refuse l’admission
- **THEN** CAB affiche le motif et indique que le portail installé continue à servir sa version effective

## ADDED Requirements

### Requirement: Vérification TED de la révision active

Pour un nouveau RUN TED, CAB MUST lier la preuve d’écriture à une révision
observée dans le consommateur réel de l’hôte. Le prévol MUST identifier la
cible, les chemins, la réservation et la restauration. Le reçu MUST
indiquer où et sur quelle révision l’essai fonctionnel s’est exécuté.

#### Scenario: Consommateur actif vérifié

- **WHEN** les fichiers du déploiement ont été modifiés sur l’hôte
- **THEN** CAB MUST vérifier que le consommateur actif charge cette révision et exécuter ou attester les essais sur ce consommateur
- **AND** les fichiers du projet source MUST garder leurs empreintes antérieures jusqu’au report autorisé

#### Scenario: Essai ou effet non vérifié

- **WHEN** l’essai échoue, porte sur un autre consommateur, utilise une révision périmée ou reste indéterminé
- **THEN** CAB MUST refuser le report et maintenir les protections de l’effet
- **AND** CAB MUST vérifier la restauration du déploiement et du service lorsqu’elle est admissible

### Requirement: Autorisation des fichiers du paquet actif CAB

CAB MUST borner l’édition des fichiers Python installés à une autorisation
administrative liée au RUN, à sa génération, aux chemins et aux empreintes
finales. CAB MUST contrôler l’installation de référence et les préimages
avant édition. Le témoin du portail MUST couvrir les chemins autorisés.

#### Scenario: Autorisation ou preuve divergente

- **WHEN** la correspondance, le contenu approuvé ou le consommateur actif diverge
- **THEN** CAB MUST bloquer l’écriture ou le report concerné et préserver les autres fichiers
