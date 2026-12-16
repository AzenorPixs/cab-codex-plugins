## MODIFIED Requirements

### Requirement: Reprise de Publication sur preuves concordantes

CAB MUST permettre de reprendre une publication interrompue en préservant les écritures et les preuves. Une tentative devenue sans objet MAY être classée sur constat vérifiable, avec son état réel et la provenance des effets existants.

#### Scenario: Bail de Changelog expiré
- **WHEN** la tentative est reprise avec une preuve d’écriture concordante
- **THEN** CAB MUST permettre la réservation du Changelog au passage Publication et conserver les autres protections.

#### Scenario: Livraison déjà couverte et tentative sans effet
- **WHEN** une livraison vérifiée couvre une tentative interrompue
- **THEN** CAB MUST permettre de classer cette tentative sur preuves sans lui attribuer la livraison ni une validation manquante.

#### Scenario: Restitution après réconciliation
- **WHEN** une reprise quitte un passage dont le journal a déjà été réconcilié
- **THEN** CAB MUST restituer ce passage sur la preuve concordante du journal courant.

#### Scenario: Remédiation d’une livraison avec artefacts avant le premier envoi

- **WHEN** un reçu de livraison avec artefacts est ouvert en remédiation et que le candidat corrigé est qualifié
- **THEN** CAB MUST vérifier pour chaque forge vierge l’état de branche et de tag attesté à l’admission, y compris les références absentes
- **AND** CAB MUST vérifier les références du reçu pour chaque forge déjà livrée
- **AND** CAB MUST revalider ces preuves avant l’effet et refuser tout état divergent ou incertain
- **AND** la remédiation MUST conserver le reçu et ne publier que le candidat qualifié sur une forge encore vierge.
