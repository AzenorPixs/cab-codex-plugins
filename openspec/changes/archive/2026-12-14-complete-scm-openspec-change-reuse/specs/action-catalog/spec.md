## MODIFIED Requirements

### Requirement: Consolider les changes couverts par SCM et SCMP

Les prompts SCM et SCMP distribués MUST appliquer le même contrat de sélection, de reprise et de retrait. SCMP coordonne son exécution en mode piloté. Les deux prompts MUST inventorier les changes actifs et archivés, comparer leurs exigences et scénarios au canon et à l’objectif, puis choisir une seule cible cohérente. Une cible ambiguë ou réservée MUST être signalée avant toute écriture.

#### Scenario: Change actif compatible

- **WHEN** un change actif couvre de façon cohérente l’objectif
- **THEN** le prompt privilégie ce change et y consolide toutes les contributions pertinentes des changes actifs et archivés qui recouvrent le périmètre validé

#### Scenario: Archive couvrant exactement et exclusivement le périmètre

- **WHEN** aucune cible active ne convient et une archive couvre tout le périmètre validé sans exigence extérieure
- **THEN** le prompt MAY réutiliser cette archive comme cible unique selon le parcours CAB applicable
- **AND** s’il propose un nouveau change qui la remplace, le plan MUST prévoir le retrait de l’archive source selon les conditions de retrait du présent contrat

#### Scenario: Reprise partielle d’un change

- **WHEN** un change couvre une partie du périmètre validé ou comporte des éléments qui restent hors de ce périmètre
- **THEN** le prompt MUST reprendre dans la cible les exigences, scénarios, tâches et preuves pertinents dans le périmètre validé, en dédupliquant les éléments communs
- **AND** le change source MUST être conservé et indiquer les éléments repris, leur destination précise et son périmètre restant sans altérer ses tâches historiques ou sa contribution statistique

#### Scenario: Archives remplaçables

- **WHEN** le change cible reprend l’ensemble du périmètre encore applicable d’une archive
- **THEN** le prompt MUST préserver la provenance des exigences, tâches, preuves et contributions statistiques, et MAY proposer le retrait de l’archive en indiquant son chemin et celui du remplacement
- **AND** il MUST conserver l’archive si l’autorisation explicite, la couverture intégrale, les preuves ou les références nécessaires font défaut

#### Scenario: Retrait d’une archive après validation du remplacement

- **WHEN** le RUN a validé et archivé le remplacement à l’étape 9 et que le retrait précis est autorisé
- **THEN** le prompt MUST faire exécuter le retrait exclusivement à l’étape 10 Nettoyage, via le parcours CAB, et vérifier son reçu avant la Publication
- **AND** le prompt MUST NOT déplacer le retrait vers une autre étape ni faire retirer une archive partiellement reprise

#### Scenario: Aucune cible réutilisable

- **WHEN** aucun change actif compatible ou archive exacte ne peut servir de cible
- **THEN** le prompt MUST proposer un seul change, reprendre toutes les contributions pertinentes à l’objectif et construire les nouveaux deltas à partir du canon actuel
- **AND** il MUST conserver l’état des tâches héritées dont les preuves restent applicables et rouvrir celles dont les critères changent ou dont les preuves doivent être renouvelées
