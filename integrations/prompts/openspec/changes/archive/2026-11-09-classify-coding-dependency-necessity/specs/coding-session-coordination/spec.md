## ADDED Requirements

### Requirement: Nécessité appréciée par opération dans cinq prompts

CISM/CISMP, ISM/ISMP et ACSP MUST qualifier chaque dépendance pertinente par
opération et phase en `OBLIGATOIRE MAINTENANT`, `DIFFÉRABLE` ou `À DÉTERMINER`.
Cette décision MUST rester distincte de la satisfaction du prérequis. Elle MUST
précéder l'exclusion, l'exécution dépendante ou le blocage global. La nouvelle
classification MUST NOT s'appliquer à SCM/SCMP ni à un autre prompt autonome
par effet d'une règle commune ; les exigences existantes MUST être préservées.

#### Scenario: Même dépendance et deux phases
- **WHEN** le contrat API permet le code local mais que l'intégration exige le service réel absent
- **THEN** la dépendance peut être différable pour le code local et obligatoire maintenant pour l'intégration
- **AND** son état de disponibilité reste inchangé dans les deux décisions.

#### Scenario: Application hors périmètre
- **WHEN** la capacité commune est consultée pendant SCM ou SCMP
- **THEN** ces nouvelles exigences de classification ne modifient ni leur contrat ni leurs versions ni leurs décisions terminales.

### Requirement: Discernement technique sourcé et limites d'autorité

Les cinq prompts MUST établir le besoin concret, le critère consommateur,
les contrats validés, les contrôles locaux possibles et les risques de reprise.
Leur justification MUST être synthétique et sourcée, sans score arbitraire.
Ils MUST NOT déduire l'obligation de la seule relation entre changes, ni
écarter une obligation explicite, inventer un contrat métier, simuler une
permission ou contourner une réservation. Un risque irréversible non autorisé
MUST suspendre l'opération concernée.

#### Scenario: Relation générique entre changes
- **WHEN** une dépendance est déclarée sans qu'une consommation actuelle soit démontrée
- **THEN** la session examine contrats, code et critères avant de conclure ; la relation seule ne suffit pas à bloquer ou à autoriser.

#### Scenario: Obligation explicite avant codage
- **WHEN** une exigence validée impose de satisfaire le prérequis avant la réalisation envisagée
- **THEN** la session le classe obligatoire maintenant et ne le rend pas différable par commodité.

#### Scenario: Permission ou réservation non accordée
- **WHEN** l'opération nécessite une permission manquante ou une ressource exclusivement réservée
- **THEN** la classification n'autorise ni cette opération ni un substitut contournant sa barrière.

#### Scenario: Risque de reprise irréversible
- **WHEN** développer sans le prérequis entraînerait un effet irréversible ou un risque non couvert par le mandat
- **THEN** la session suspend cette opération et propose la décision nécessaire, en préservant les autres travaux autorisés.

### Requirement: Conduite adaptée à la qualification

Pour une dépendance obligatoire maintenant non satisfaite, la session MUST
reporter les seules opérations concernées. Pour une dépendance différable,
elle MUST poursuivre le travail utile et vérifiable dans le périmètre autorisé,
avec contrats établis et risques de reprise limités et réversibles. Si la
nécessité est à déterminer, elle MUST mener une investigation ciblée et ne
présumer ni satisfaction ni autorisation. Les autres travaux autorisés MUST
pouvoir avancer.

#### Scenario: Service absent et tests locaux pertinents
- **WHEN** interfaces, données et comportements validés permettent du code utile et des tests locaux conformes sans service réel
- **THEN** la session peut classer le service différable pour ces opérations et les réaliser
- **AND** les contrôles exigeant le service réel restent en attente, sans déclarer l'intégration réussie.

#### Scenario: Donnée essentielle indisponible
- **WHEN** une opération exige une donnée effective manquante et qu'aucun travail utile conforme ne peut la précéder
- **THEN** elle reste empêchée par une dépendance obligatoire maintenant et les autres opérations sont examinées séparément.

#### Scenario: Contrat incertain
- **WHEN** les sources ne permettent pas de déterminer le comportement requis ou sont contradictoires
- **THEN** la qualification reste à déterminer, avec vérification ciblée ou décision à obtenir avant l'opération concernée, sans inventer le contrat.

### Requirement: Décision traçable et réévaluation aux frontières utiles

La session MUST consigner cible, opération/phase, dépendance et état observé,
qualification, justification, sources datées, travail permis, contrôles différés,
risques et condition de réexamen dans un suivi déjà autorisé. Elle MUST réévaluer
avant consommation réelle, à la reprise et après changement de contrat, preuve
ou périmètre. Elle MUST conserver l'historique et MUST NOT transformer un report
local en suppression définitive du prérequis ou en attente automatique.

#### Scenario: Passage du code local à l'intégration
- **WHEN** la session atteint l'intégration qui consomme une dépendance précédemment différée
- **THEN** elle requalifie le besoin et vérifie sa satisfaction avant cette opération, sans réutiliser le report comme permission.

#### Scenario: Nouvelle preuve ou reprise
- **WHEN** une preuve invalide le contrat retenu, le périmètre change ou la session reprend
- **THEN** les décisions affectées sont réévaluées avec leur historique sans invalider arbitrairement les autres preuves.

### Requirement: Autorité direct et piloté préservée

En CISM/ISM directs, l'agent MUST apprécier la nécessité dans son mandat.
En CISMP/ISMP, l'orchestrateur MUST valider la qualification sur les preuves
du codeur avant les mandats concernés ; ACSP MUST lui proposer la décision
sans s'accorder de droit supplémentaire. Les décisions réservées MUST rester
au développeur. CISM/CISMP MUST conserver ce contrat dans leurs sous-jobs
autorisés sans l'étendre aux invocations autonomes des autres prompts.

#### Scenario: Proposition du codeur piloté
- **WHEN** ACSP identifie une dépendance technique susceptible d'être différée
- **THEN** il présente justification, risques et contrôles à l'orchestrateur et attend l'autorisation du mandat correspondant avant d'agir.

#### Scenario: Sous-job de sélection dans un cycle
- **WHEN** CISM ou CISMP exécute son sous-job de sélection ou d'implémentation
- **THEN** la classification accompagne ses décisions dans le périmètre du cycle sans déclencher une autre session ni modifier le contrat d'un prompt autonome.

### Requirement: Preuves et critères globaux conservés

La session MUST distinguer réalisation locale, contrôles exécutés et validations
différées. Elle MUST NOT cocher une tâche ou archiver un change dont les critères
restent incomplets. Avant blocage global pour dépendance, elle MUST examiner
les opérations et parties utiles restantes et justifier leur empêchement.
Les choix pause/arrêt et autres conditions terminales propres aux cinq prompts
MUST rester applicables après épuisement du travail autorisé.

#### Scenario: Partie locale achevée et intégration en attente
- **WHEN** une tâche globale exige l'intégration et que seuls le code et les tests locaux sont réalisés
- **THEN** la session conserve ces preuves et laisse la tâche globale ouverte sans déclarer l'intégration validée.

#### Scenario: Aucun travail utile restant
- **WHEN** toutes les opérations utiles restantes sont empêchées par des besoins obligatoires non satisfaits ou des décisions indispensables non obtenues
- **THEN** la session justifie les empêchements et applique sa procédure terminale sans inventer une réussite ni une obligation de surveillance.
