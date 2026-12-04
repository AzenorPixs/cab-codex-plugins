## ADDED Requirements

### Requirement: Profil TED pour le catalogue actif de CAB

Le profil TED CAB MUST lire la version dans le manifeste officiel et réserver
les documents actifs exacts du catalogue sous habilitation administrative
liée au RUN. CAB MUST vérifier les empreintes des fichiers et de leur
projection, préserver une copie restaurable et utiliser son mécanisme de
publication atomique.

#### Scenario: Profil CAB correctement qualifié
- **WHEN** la version du manifeste, les sources et les révisions servies concordent
- **THEN** CAB admet les seuls documents prompt, index et référence commune énumérés dans l'habilitation.

#### Scenario: Projection ou empreinte divergente
- **WHEN** un document actif ou sa projection diffère de la version attendue
- **THEN** CAB refuse la poursuite et préserve le document divergent.

#### Scenario: Marqueur historique
- **WHEN** TED qualifie un déploiement de fichiers ordinaire et son marqueur numérique
- **THEN** les contrôles du parcours texte restent applicables.
