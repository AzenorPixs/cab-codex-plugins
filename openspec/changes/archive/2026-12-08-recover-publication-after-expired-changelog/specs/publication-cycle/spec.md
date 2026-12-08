## ADDED Requirements

### Requirement: Reprise de Publication sur preuves concordantes

CAB MUST permettre de reprendre une publication interrompue en préservant les écritures et les preuves. Une tentative devenue sans objet MAY être classée sur constat vérifiable, avec son état réel et la provenance des effets existants.

#### Scenario: Bail de Changelog expiré
- **WHEN** la tentative est reprise avec une preuve d’écriture concordante
- **THEN** CAB MUST permettre la réservation du Changelog au passage Publication et conserver les autres protections.

#### Scenario: Livraison déjà couverte et tentative sans effet
- **WHEN** une livraison vérifiée couvre une tentative interrompue
- **THEN** CAB MUST permettre de classer cette tentative sur preuves sans lui attribuer la livraison ni une validation manquante.

### Requirement: Concordance Git à la reprise de Publication

CAB MUST vérifier les différences d’index au regard du résultat à publier. Toute divergence qui pourrait écraser un changement concurrent MUST rester protégée.

#### Scenario: Entrée Git identique
- **WHEN** l’index commun a évolué mais contient la même entrée que la révision qualifiée
- **THEN** CAB MUST admettre cette concordance et conserver les autres entrées.
