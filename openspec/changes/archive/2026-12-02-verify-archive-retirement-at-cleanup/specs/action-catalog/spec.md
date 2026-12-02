## MODIFIED Requirements

### Requirement: Consolider les changes couverts par SCM et SCMP

Les prompts SCM et SCMP distribués MUST inventorier les changes actifs et archivés et comparer les candidats aux exigences canoniques et à l’objectif. Ils MUST retenir une seule cible cohérente et privilégier la reprise d’un change actif. Une cible ambiguë ou réservée MUST être signalée avant toute écriture.

#### Scenario: Change actif compatible

- **WHEN** un change actif couvre de façon cohérente l’objectif
- **THEN** le prompt reprend ce change dans le périmètre autorisé et cite les archives utiles

#### Scenario: Archives remplaçables

- **WHEN** aucune cible active ne convient et une ou plusieurs archives peuvent être intégralement reprises sous un objectif cohérent
- **THEN** le prompt propose une cible active de remplacement unique, conserve les tâches et preuves historiques et prépare uniquement les nouveaux deltas à partir du canon actuel
- **AND** il exige l’archivage réussi, la vérification des références et des preuves, y compris les statistiques, et l’autorisation du retrait avant de supprimer les seuls dossiers intégralement remplacés. Le retrait est effectué au Nettoyage et sa preuve conditionne la Publication

#### Scenario: Aucune cible réutilisable

- **WHEN** aucun change existant ne peut être repris ou remplacé intégralement
- **THEN** le prompt justifie la création proposée, regroupe les deltas sous un objectif unique et cite les archives pertinentes
