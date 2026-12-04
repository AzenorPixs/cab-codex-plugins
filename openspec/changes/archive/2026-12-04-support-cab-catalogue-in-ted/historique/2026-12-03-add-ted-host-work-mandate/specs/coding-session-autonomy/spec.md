## ADDED Requirements

### Requirement: Qualification TED du déploiement local

Avant d'admettre une intervention TED, CAB SHALL établir que le projet est déployé sur l'hôte de la session, que sa version est celle des sources et que le compte effectif a les droits requis sur le périmètre. CAB SHALL identifier la correspondance des fichiers et qualifier leur restauration avant écriture.

#### Scenario: Prérequis manquant

- **WHEN** le déploiement, la version ou les droits ne peuvent pas être établis
- **THEN** CAB conserve le motif et les règles usuelles d'exécution s'appliquent

#### Scenario: Déploiement qualifié

- **WHEN** tous les prérequis sont établis
- **THEN** les modifications et essais TED portent sur le déploiement réservé sur l'hôte

### Requirement: Restauration TED protégée

CAB SHALL lier les modifications TED à un état initial restaurable et contrôler la dérive avant la restauration ou le report. Une modification concurrente ou un effet indéterminé SHALL maintenir les protections des fichiers concernés.

#### Scenario: Essai ou revue en échec

- **WHEN** une modification TED est refusée par les contrôles ou la revue
- **THEN** les sources restent intactes et la restauration intervient si les empreintes établissent qu'elle peut être effectuée

#### Scenario: Dérive concurrente

- **WHEN** un fichier déployé a changé depuis le dernier état attesté
- **THEN** CAB suspend l'opération qui l'écraserait et indique le fichier concerné
