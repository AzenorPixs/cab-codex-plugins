## MODIFIED Requirements

### Requirement: Reconnaissance native d’un report TED publié

Lorsqu’un contrat exige le producteur natif ted-host, CAB MUST reconnaître le report attesté d’un RUN publié à partir de ses propres événements et de son commit publié.

#### Scenario: Clôturer un RUN dont le report TED est déjà acquis

- **WHEN** les événements du contrôle actif, de la revue et du report concordent avec la révision TED, qu’un test sur cette révision a réussi avant le report et que les octets reportés concordent avec le commit du reçu de publication
- **THEN** CAB enregistre une preuve immuable rattachée à ce même RUN et à cette publication
- **AND** la clôture réutilise la preuve sans réémettre le report ni la publication

#### Scenario: Refuser une preuve TED divergente

- **WHEN** un événement, une empreinte, une étape de test ou un fichier du commit ne concorde pas
- **THEN** CAB conserve le motif de preuve manquante et ne déduit aucune nouvelle réussite

#### Scenario: Corriger un contrat Git seul après un report TED

- **WHEN** avant tout effet Git, l’administrateur système confirme la révision du contrat d’un RUN direct Git seul dont le nettoyage est validé, et dont l’exigence de disponibilité concerne le report TED natif
- **THEN** CAB MUST vérifier ses événements ordonnés, un reçu de test sur la révision reportée, les empreintes des sources qualifiées, l’archive et l’absence d’effet actif ou indéterminé
- **AND** CAB MUST reclasser la seule exigence concernée comme vérification ted-host en conservant ses critères, les reçus observés, le RUN et la politique de version
- **AND** la publication suit son passage normal et le report TED est reconnu sur le commit livré, sans rejouer le déploiement
- **AND** une demande identique retrouve son reçu, tandis qu’une révision ou une preuve divergente interdit la correction

#### Scenario: Requalifier les sources Git dont la base a avancé après report

- **WHEN** un RUN de publication Git seule a un report TED natif attesté et un rapprochement d’index CAB vers sa base courante
- **THEN** CAB MUST exécuter les seuls contrôles locaux prévus au contrat dans l’atelier Git en lecture seule malgré un écart de version avec l’hôte
- **AND** CAB MUST vérifier la provenance du report avant d’admettre les contrôles et conserver les résultats du contrôle Git et du report avec leurs révisions respectives
- **AND** une opération d’écriture ou de déploiement reste soumise au routage TED normal
- **AND** un contrôle de sources MUST NOT tenir lieu de nouveau contrôle sur le service actif ni remplacer la comparaison de la preuve TED au commit publié
