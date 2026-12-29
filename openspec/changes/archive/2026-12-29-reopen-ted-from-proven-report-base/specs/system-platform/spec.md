## MODIFIED Requirements

### Requirement: Reprise TED sous NV après mise à jour commune

CAB MUST permettre la reprise avant qualification d’un déploiement TED actif sous NV si l’hôte et les sources ont reçu la même version supérieure et que les empreintes des fichiers candidats sont intactes. CAB MUST vérifier l’ancienne empreinte et la conservation de la version courante. Un candidat de paquet déjà admis MUST être requalifiable sur la référence complète de son admission. CAB MUST vérifier séparément la version courante attendue pour la clôture.

#### Scenario: Nouvel état commun attesté

- **WHEN** la version de l’hôte et des sources est désormais la même et a été attestée par le RUN sous NV
- **THEN** CAB réconcilie la version du candidat TED actif en conservant les fichiers et leurs empreintes
- **AND** les contrôles du RUN doivent porter sur la nouvelle empreinte

#### Scenario: Source, version ou candidat divergent

- **WHEN** l’une de ces preuves manque ou que les fichiers candidats ont divergé
- **THEN** CAB conserve le candidat initial et refuse la reprise de version

#### Scenario: Moteur mis à jour avec un candidat de paquet déjà admis

- **WHEN** la copie privée, le manifeste d’admission, l’état attendu des fichiers et les preuves du RUN sont encore vérifiables
- **THEN** CAB MUST vérifier le payload complet de référence, l’identité et les droits des chemins, puis permettre la poursuite sur le même RUN avec des contrôles frais et les réservations applicables
- **AND** CAB MUST préserver l’admission et les reçus antérieurs, et bloquer la reprise en présence d’une divergence ou d’un effet indéterminé.

#### Scenario: Reprendre un report préservé sur une base Git attestée

- **WHEN** la version du paquet installé et celle des sources convergent après un report TED et le fichier de travail conserve les octets reportés
- **THEN** CAB MUST accepter la base du paquet si le même contenu est vérifié sur la base Git attestée du RUN au moment du report et sur sa base Git courante
- **AND** CAB MUST appliquer les contrôles d’identité, d’autorité, d’accès et de réservation existants puis exiger une qualification sur la nouvelle révision
- **AND** CAB MUST refuser cette voie si le fichier de travail ou l’une des preuves Git diverge.
