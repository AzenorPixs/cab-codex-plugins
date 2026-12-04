## MODIFIED Requirements

### Requirement: Nettoyage vérifié avant Publication

CAB MUST vérifier à l’étape Nettoyage les fichiers temporaires et les
ressources de tous les tests du RUN, quelle que soit leur issue. La
publication MUST attendre la restitution prouvée et conserver les reçus
durables. Un résultat indéterminé MUST conserver ses protections. CAB MUST
ouvrir ce nettoyage à l’étape 10 du profil prévu et remettre un inventaire
Git filtré en lecture seule.

#### Scenario: Fichier suspect dans le projet

- **WHEN** le codeur identifie un candidat à la suppression dans l’inventaire
- **THEN** il soumet le chemin et son motif au développeur pour validation avant suppression
- **AND** la collecte CAB préserve les fichiers du projet et exclut les chemins protégés

#### Scenario: Ancienne étape Vacante

- **WHEN** un RUN conserve le profil historique avec une étape 10 Vacante
- **THEN** CAB conserve le libellé et la validation vide de ce passage

#### Scenario: Ressource de test encore présente

- **WHEN** l’atelier, un processus ou une ressource réservée par un test subsiste ou que son état demeure indéterminé
- **THEN** CAB MUST refuser la validation du Nettoyage et la Publication jusqu’à restitution vérifiée

#### Scenario: Nouveau test après Nettoyage

- **WHEN** le RUN revient aux vérifications après une validation du Nettoyage
- **THEN** CAB MUST exiger un nouveau Nettoyage avant Publication

## ADDED Requirements

### Requirement: Exclusion des résidus de test des livraisons

CAB MUST contrôler l’arbre Git candidat entier et les chemins des artefacts
produits avant leur publication. Les profils navigateur et les racines
temporaires connues MUST être exclus des livraisons. Le retrait Git autorisé
d’entrées déjà suivies MUST préserver leurs fichiers de travail.

#### Scenario: Profil déjà présent ou réintroduit

- **WHEN** le candidat final contient un ancien profil suivi ou un nouveau profil de test
- **THEN** CAB MUST refuser la publication et retourner le diagnostic expurgé
