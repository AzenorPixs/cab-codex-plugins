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

#### Scenario: Requalification après un retrait d’archive

- **WHEN** un retrait validé dans le RUN change la révision qualifiée
- **THEN** CAB MUST vérifier le reçu du retrait et requalifier les contrôles du même RUN sur la révision résultante avant de retirer son atelier
- **AND** CAB MUST retenir le passage suivant si une preuve est absente, périmée ou indéterminée

#### Scenario: Reprendre avec un atelier déjà retiré

- **WHEN** un RUN dont le retrait a été vérifié doit requalifier ses preuves et que son atelier a déjà été supprimé
- **THEN** CAB MUST permettre de recréer l’atelier et relancer les seuls contrôles prévus pour ce RUN
- **AND** un parcours TED Web reporté MUST vérifier les mêmes ressources servies, les sources reportées, l’adaptateur et les versions effectives avant de renouveler sa preuve
- **AND** CAB MUST conserver le retrait existant sans le réémettre et ne modifier aucune ressource active pendant la requalification
