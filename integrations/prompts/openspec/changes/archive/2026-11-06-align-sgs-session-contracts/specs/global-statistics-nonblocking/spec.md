## ADDED Requirements

### Requirement: Contrat commun du moteur de rapports
Les douze prompts producteurs SHALL utiliser CHANGE avec des preuves isolées,
puis tenter DELTA séparément. Le rapport individuel SHALL rester indépendant
d’un incident global. Une invocation manuelle SGS SHALL rester REBUILD.

#### Scenario: Échec global
- **WHEN** la récupération ou le delta global échoue
- **THEN** le rapport individuel vérifié et la clôture restent possibles

### Requirement: Compatibilité des rapports et du pilotage
RCAM et ses consommateurs SHALL conserver le chemin et la structure d’un
rapport existant. Sous CAB, le mandat REPORT SHALL couvrir le rapport et son
candidat exact ; l’orchestrateur SHALL appeler le delta sous autorisation
distincte sans élargir ce mandat. Les identités d’agents SHALL être libres.

#### Scenario: Rapport historique
- **WHEN** une archive possède un rapport différent de la forme canonique
- **THEN** le chemin explicite est conservé et les résultats sont ajoutés en annexe

#### Scenario: Agents quelconques
- **WHEN** le codeur ou l’orchestrateur n’est ni Codex ni OpenCode
- **THEN** ses mesures attestées sont admissibles selon son rôle et le périmètre de chaque indicateur


### Requirement: Suivi initialisé avant les tâches
La session MUST vérifier VERSION et initialiser le suivi dès l’amorçage après
les sources requises, avant l’exploration métier. Elle MUST conserver session,
borne de début, deux rôles et sources disponibles, puis rattacher le change
autorisé avant sa première tâche. Un compteur non observé MUST rester inconnu.
Une reprise MUST préserver les identifiants et signaler les lacunes.

#### Scenario: Session directe ou pilotée
- **WHEN** la session démarre puis sélectionne son change
- **THEN** le contexte est initialisé à l’amorçage puis rattaché au change autorisé, sans sonde de pilotage implicite en mode direct


### Requirement: Nettoyage des statistiques après rapport durable
Après vérification du rapport individuel, la clôture MUST intégrer les données
statistiques rattachées au change dans l’effacement terminal des briques CAB,
après le nettoyage natif des sessions. Les branches TERMINÉ et BLOQUÉ pour
dépendance MUST être couvertes. Les pairs, rapports durables et états de reprise
prévus MUST être préservés. Un résultat non vérifié MUST rester un échec explicite.

#### Scenario: Rapport archivé ou blocage documenté
- **WHEN** le rapport est vérifié et les conditions de clôture sûre sont satisfaites
- **THEN** les statistiques du change sont effacées avec les états CAB puis leur absence est vérifiée sur disque et en mémoire

#### Scenario: Statistiques partagées
- **WHEN** une observation historique contient le change et un pair
- **THEN** seule la référence du change est retirée et les données du pair restent conservées
