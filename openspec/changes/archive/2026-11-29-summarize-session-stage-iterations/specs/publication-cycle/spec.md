## ADDED Requirements

### Requirement: Cumul des itérations dans chaque onglet d’étape

CAB MUST afficher, après le titre de chaque étape observée et son séparateur vertical, une seule ligne « Totale de toutes les itérations de cette étape » comportant la durée et le coût cumulés. Le pictogramme près du titre représente le dernier état observé. Les durées, compteurs de tokens par rôle et catégorie et coûts du bloc à trois colonnes MUST cumuler tous les passages de cette étape. CAB MUST omettre les lignes de suivi par cycle avec « Compteurs mesurés ».

#### Scenario: Consulter une étape qui possède plusieurs passages

- **WHEN** une étape possède plusieurs passages
- **THEN** les deux valeurs après le titre sont la durée cumulée et le coût total en dollars
- **AND** les compteurs de tokens figurent dans le bloc à trois colonnes
- **AND** le libellé « Dernier Cycle de cette étape » est absent
- **AND** les diagnostics de mesure en attente ou indéterminée restent visibles.

#### Scenario: Étape sans passage

- **WHEN** une étape ne possède aucun passage
- **THEN** l’en-tête affiche le titre seul.

### Requirement: Coût total persisté des itérations d’une étape

La première colonne de « Itérations de l’étape » et de « LLM par itérations de l’étape » MUST s’intituler « Itérations ». Dans « Itérations de l’étape », la colonne Coût MUST précéder immédiatement État. PostgreSQL MUST conserver la somme des coûts applicables à un passage, pour tous les rôles et catégories. La lecture initiale MUST utiliser cette valeur et Electric MUST propager ses changements sans rechargement.

#### Scenario: Consulter et actualiser un passage

- **WHEN** un coût calculable est disponible, y compris pour un passage historique
- **THEN** le tableau affiche le montant enregistré avec une virgule et quatre décimales
- **AND** un montant observé nul affiche zéro et un montant inconnu affiche un tiret
- **AND** une modification du coût persisté actualise le détail de la session.

## MODIFIED Requirements

### Requirement: Agents observés des passages d’étape

CAB MUST conserver dans PostgreSQL, dans `sessions_agents`, les modèles et niveaux de raisonnement observés pour les passages et rôles applicables. CAB MUST résoudre le fournisseur depuis le catalogue des modèles et fournisseurs lorsque le rapprochement est univoque. Le détail du RUN MUST afficher « LLM par itérations de l’étape » directement sous « Itérations de l’étape » dans le même espace de défilement.

#### Scenario: Observer le rôle et les réglages

- **WHEN** un modèle est observé pendant un tour qui recoupe un passage
- **THEN** CAB conserve le modèle, le raisonnement disponible et le type « Codage » ou « Orchestrateur » établi dans le RUN
- **AND** une nouvelle collecte des mêmes réglages ne duplique pas la ligne
- **AND** un fournisseur ambigu ou un raisonnement absent demeure indisponible

#### Scenario: Aligner Agents sous Cycle

- **WHEN** le tableau « Itérations de l’étape » est affiché
- **THEN** « LLM par itérations de l’étape » suit immédiatement « Itérations de l’étape », avec les mêmes trois premières colonnes et les mêmes largeurs
- **AND** Type est dimensionné pour « Orchestrateur » suivi de deux espaces et Fournisseurs précède les quatre coûts
- **AND** les quatre coûts suivent les bords et largeurs du dernier groupe de coûts du tableau des itérations
- **AND** Raisonnement précède la colonne LLM, dont le nom de modèle occupe le reste sans retour à la ligne
- **AND** un tarif par type indisponible reste vide

#### Scenario: Tarif par identifiant observé

- **WHEN** CAB dispose de l’identifiant natif du modèle d’un codeur ou d’un orchestrateur
- **THEN** le tableau Agents affiche les tarifs d’entrée, de sortie, de lecture et d’écriture du cache depuis l’entrée exacte de ce fournisseur dans le catalogue. Chaque cellule affiche le nombre arrondi à quatre décimales avec une virgule, sans suffixe monétaire ni mention du million
- **AND** un tarif nul s’affiche avec sa valeur zéro
- **AND** une correspondance ambiguë ou incompatible avec le fournisseur observé laisse les tarifs vides
- **AND** les montants de coût observés restent des données distinctes des tarifs du catalogue

### Requirement: Coûts et Agents dans le résumé du cycle

Le Résumé d'un RUN MUST afficher chacun des quatre coûts sous le compteur correspondant pour l’ensemble des cycles du RUN, avec les deux-points alignés. Le récapitulatif MUST se terminer par le coût total, tous rôles et catégories applicables compris. Les montants MUST être présentés avec quatre décimales et une virgule.

#### Scenario: Lire la durée totale et les coûts alignés

- **WHEN** le récapitulatif de tous les cycles est affiché
- **THEN** le récapitulatif unique suit le titre « Les 12 étapes du cycle » et son séparateur vertical
- **AND** le texte « Durée : » suit « Totale de tous les cycles : » et précède la durée
- **AND** chaque coût et son compteur restent alignés lors d’un retour à la ligne.

#### Scenario: Consulter les itérations et leur état

- **WHEN** le tableau « Itération du cycle des 12 étapes » est affiché
- **THEN** sa première colonne s’intitule « Itérations »
- **AND** la colonne Coût précède immédiatement État et présente le coût total de l’itération avec quatre décimales
- **AND** la colonne État affiche la coche verte, l’avertissement ou l’indicateur en cours selon l’état
- **AND** chaque pictogramme porte un libellé accessible et aucun texte d’état n’est affiché dans la cellule.

#### Scenario: Consulter le total et les coûts par itération

- **WHEN** des montants existent pour les passages des itérations
- **THEN** les quatre colonnes de coûts suivent les quatre compteurs par rôle dans Itérations du cycle
- **AND** le Résumé cumule les montants enregistrés, un coût manquant pour un compteur observé rend le cumul concerné indisponible, et un montant nul est affiché comme zéro.

#### Scenario: Cumuler les passages de chaque étape dans le Résumé

- **WHEN** une étape du RUN possède plusieurs passages
- **THEN** son bloc dans le Résumé affiche la durée, les quatre compteurs et le coût total cumulés sur tous ses passages
- **AND** les mesures indisponibles sont signalées et les valeurs nulles observées restent visibles
- **AND** les onglets détaillés affichent leur propre cumul de durée et de coût.

#### Scenario: Lire et actualiser le coût d’une itération

- **WHEN** CAB calcule le coût d’une itération active ou historique
- **THEN** PostgreSQL conserve la somme des coûts de tokens applicables à cette itération
- **AND** un coût inconnu reste indisponible et un total observé nul s’affiche comme zéro
- **AND** la lecture initiale utilise le coût enregistré et Electric propage ses changements sans rechargement.

#### Scenario: Consulter les périodes de modèle

- **WHEN** des modèles sont observés pendant une itération
- **THEN** « LLM par itération du cycle des 12 étapes » suit le tableau des itérations
- **AND** sa première colonne s’intitule « Itérations » et Raisonnement et LLM suivent immédiatement Fournisseurs
- **AND** les quatre tarifs ont les mêmes bords et largeurs que le dernier groupe de coûts d’Itérations du cycle.

#### Scenario: Regrouper les observations d’un LLM dans un cycle

- **WHEN** douze périodes du même cycle ont le même rôle, LLM, raisonnement, fournisseur et tarifs, y compris si elles sont espacées
- **THEN** le Résumé affiche une seule ligne avec le premier début et la dernière fin observée
- **AND** la fin reste vide si une période du groupe est encore ouverte
- **AND** des réglages différents apparaissent sur des lignes distinctes.

## REMOVED Requirements

### Requirement: Dernier cycle dans le titre de chaque étape

**Reason**: Le titre de l’étape accompagne désormais les totaux de tous ses passages.
**Migration**: Appliquer « Cumul des itérations dans chaque onglet d’étape ».
