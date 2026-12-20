## MODIFIED Requirements

### Requirement: Suppression explicite d'une session CAB
CAB MUST proposer une corbeille à droite de la ligne et une prévisualisation de
suppression transactionnelle du RUN sélectionné et de ses données propres.
La confirmation irréversible et, en cas de transversalité, la confirmation des
liens partagés MUST être exigées. SID, change et import partagés MUST être
conservés. La suppression MUST refuser un effet, bail, reçu ou incident non résolu.
Les fichiers de la copie principale MUST NOT être supprimés et un reçu minimal MUST subsister.

#### Scenario: Session partagée
- **WHEN** le RUN partage son SID, son change, son import ou ses avis avec d'autres RUN
- **THEN** la fenêtre affiche les liens et exige une confirmation supplémentaire ; toute référence de coordination encore utilisée empêche la suppression

#### Scenario: Validation fraîche et suppression
- **WHEN** une session CLOSED prouvée est confirmée sur un aperçu courant
- **THEN** CAB supprime ses enregistrements propres atomiquement, conserve les ressources partagées et restitue le même reçu après une répétition de la même requête


#### Scenario: Copie Git privée admissible

- **GIVEN** la branche privée et son worktree enregistrés sont propres, intégrés à la branche principale et sans autre propriétaire
- **WHEN** la suppression du RUN est confirmée sur un aperçu courant
- **THEN** CAB MUST enregistrer la cible Git dans son reçu, retirer le dossier et son enregistrement Git puis supprimer cette seule référence privée.
- **AND** CAB MUST conserver le SID partagé, les autres RUNs et les preuves de livraison.

#### Scenario: Copie Git protégée ou changeant après l’aperçu

- **WHEN** la copie est modifiée, partagée, non intégrée ou son identité diverge
- **THEN** CAB MUST préserver la copie Git et exposer le motif sans effacer des données étrangères.

#### Scenario: Nettoyage interrompu

- **WHEN** l’enregistrement du RUN a été supprimé mais le nettoyage Git est interrompu
- **THEN** CAB MUST vérifier l’intention du reçu, les ressources effectivement absentes et le commit avant de poursuivre les seules étapes restantes.
- **AND** une demande identique MUST restituer le même résultat, et un identifiant utilisé pour une intention différente MUST être refusé.
