## Purpose

Définir le contrôle initial de fraîcheur et la conservation du choix PLLM
durant une session de codage pilotée et tous ses sous-jobs.

## ADDED Requirements

### Requirement: Contrôle de fraîcheur exclusivement initial

Les onze prompts pilotés MUST limiter le contrôle de fraîcheur de huit heures
au démarrage initial de la session portée par le RUN parent. La sélection
réutilisée MUST être Valide et évaluée dans la publication ; publication et
évaluation MUST avoir strictement moins de 28 800 secondes, calculées depuis
leurs horodatages ISO 8601 avec fuseaux, sans utiliser la date du fichier.

#### Scenario: Rapport initial récent et valide

- **WHEN** la session démarre avec une publication et une évaluation valides de moins de huit heures
- **THEN** le parent réutilise le choix sans nouveau benchmark et effectue la qualification native initiale requise.

#### Scenario: Rapport initial inexploitable ou trop ancien

- **WHEN** au démarrage le rapport est absent, inexploitable, sans horodatage vérifiable, futur, ou que l'un des deux âges atteint huit heures
- **THEN** le parent exécute l'évaluation automatique existante et relit sa publication achevée sans assimiler une interruption à une publication réussie.

### Requirement: Conservation du choix durant la session

Les tâches, changements de change dans le même cycle, sous-jobs, pauses,
reprises et compactages MUST conserver le choix vérifié du RUN parent.
Le dépassement de huit heures MUST NOT déclencher de réévaluation,
d'interruption ou de nouveau prévol. Une nouvelle publication MUST NOT
remplacer spontanément ce choix ; une lecture MUST NOT renouveler les dates.

#### Scenario: Reprise après huit heures

- **WHEN** une même session reprend avec un modèle fonctionnel et un rapport désormais âgé de huit heures ou plus
- **THEN** elle conserve son choix sans évaluation, interruption ni prévol motivé par cet âge.

#### Scenario: Nouveau sous-job ou compactage

- **WHEN** un sous-job démarre, le cycle change de change ou le contexte est compacté pendant la même session
- **THEN** le choix du parent est conservé sans nouveau contrôle de fraîcheur.

### Requirement: Exceptions explicites

En cours de session, seuls une panne réelle du modèle appliqué ou une
instruction explicite du développeur MUST permettre une réévaluation ou un
repli vers une politique de priorité inférieure. Un échec de test métier ou
un défaut CAB seul MUST NOT être assimilé à une panne du modèle.

#### Scenario: Instruction explicite

- **WHEN** le développeur demande une réévaluation en cours de session
- **THEN** le parent peut réévaluer et qualifie tout nouveau choix avant transmission métier.

### Requirement: Récupération sûre après panne

Une panne réelle MUST suspendre le mandat et déclencher une réévaluation
immédiate quel que soit l'âge du rapport. Le parent MUST réconcilier effets
et permissions avant la bascule automatique vers la première politique
disponible de priorité inférieure, qualifiée par prévol natif. En l'absence
de politique admissible, il MUST suspendre le travail et avertir le
développeur, puis attendre son instruction sans réessai automatique.

#### Scenario: Panne réelle du modèle

- **WHEN** le modèle appliqué ne fonctionne plus pendant la session
- **THEN** le parent suspend le mandat concerné, réévalue, réconcilie puis qualifie le premier repli inférieur disponible sans rejouer de permission consommée.

#### Scenario: Aucun repli admissible

- **WHEN** aucune politique admissible n'est disponible après l'évaluation
- **THEN** le travail ne démarre pas ou ne se poursuit pas ; le développeur est averti et son instruction est attendue sans réessai automatique.

### Requirement: Cohérence documentaire et référentiel du protocole

Les onze blocs MUST être identiques pour ce contrat et cohérents avec INDEX.md,
TECHNICAL.md et CHANGELOG.md. ancien protocole local MUST être modifié uniquement
dans /home/devops/datas/template ; les copies consommatrices MUST NOT être
modifiées par ce change. Les copies consommatrices MUST NOT faire autorité ;
leur mise à jour éventuelle relève d’une propagation distinctement autorisée
depuis template. Les prévols requis après maintenance et les validations CAB
MUST rester applicables.

#### Scenario: Copie consommatrice portant une ancienne règle

- **WHEN** une copie consommatrice porte encore une ancienne règle
- **THEN** seule la source template est modifiée ; la copie reste inchangée tant qu’aucune propagation n’est explicitement autorisée, sans être utilisée comme référence du contrat actuel.

#### Scenario: Maintenance du raccord

- **WHEN** une maintenance du raccord exige des contrôles avant reprise
- **THEN** ses prévols et contrôles CAB restent requis indépendamment de l'âge du rapport PLLM.
