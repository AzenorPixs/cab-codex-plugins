## MODIFIED Requirements

### Requirement: Version initiale et preuves du déploiement TED

CAB MUST comparer la version effective du déploiement à la version des sources avant d’admettre TED. Après l’admission, les étapes de travail, restauration, essai, revue et report MUST contrôler les chemins et les empreintes des fichiers réservés indépendamment de la version de l’artefact installé.

#### Scenario: Artefact antérieur pendant le travail

- **WHEN** TED a qualifié le déploiement et les fichiers réservés correspondent à l’état attendu
- **THEN** la version de l’artefact installé ne bloque ni l’essai sur l’hôte ni le report des fichiers revus

#### Scenario: Version initiale divergente

- **WHEN** la version effective du déploiement diffère de celle des sources au prévol
- **THEN** CAB MUST refuser l’admission TED avant tout effet

#### Scenario: Répertoires parents traversables sans droit de lecture

- **WHEN** la lecture des fichiers du prévol traverse des répertoires accessibles par recherche sous l’UID du codeur
- **THEN** CAB MUST pouvoir ouvrir les fichiers admissibles sans exiger le droit de lister leurs répertoires parents, pour tout projet et profil concerné.
- **AND** CAB MUST conserver les contrôles d’accès au fichier, le refus des liens symboliques et les protections du report et des écritures réservées.

#### Scenario: Accès au candidat après le prévol

- **WHEN** une lecture, une édition réservée ou une restauration vise un fichier admissible à travers les mêmes parents
- **THEN** CAB MUST appliquer le lecteur commun et conserver les contrôles d’identité, d’accès, de lien, de réservation et d’empreinte.

### Requirement: Restauration TED protégée

CAB SHALL lier les modifications TED à un état initial restaurable et contrôler la dérive avant la restauration ou le report. Une modification concurrente ou un effet indéterminé SHALL maintenir les protections des fichiers concernés.

#### Scenario: Essai ou revue en échec

- **WHEN** une modification TED est refusée par les contrôles ou la revue
- **THEN** les sources restent intactes et la restauration intervient si les empreintes établissent qu'elle peut être effectuée

#### Scenario: Dérive concurrente

- **WHEN** un fichier déployé a changé depuis le dernier état attesté
- **THEN** CAB suspend l'opération qui l'écraserait et indique le fichier concerné

#### Scenario: Report vers une source d’écriture isolée

- **WHEN** un déploiement TED distinct des sources dispose d’un diff revu, d’essais réussis et d’une racine d’écriture isolée
- **THEN** CAB MUST appliquer et vérifier le report dans cette racine et contrôler son identité, la révision qualifiée et les réservations actives.
- **AND** CAB MUST réutiliser cette racine pour la preuve de report exigée en publication.
