## ADDED Requirements

### Requirement: Preuves des tâches historiques sans identifiant

CAB MUST accepter une référence non ambiguë pour une tâche historique
sans numéro et conserver les références numérotées existantes.

#### Scenario: Deux libellés historiques identiques

- **WHEN** le document contient deux tâches distinctes portant le même libellé
- **THEN** la ligne et l’empreinte du document distinguent leurs références et CAB contrôle chacune.

#### Scenario: Retrait Git préparé ou publié

- **WHEN** l’effet reste isolé dans le worktree
- **THEN** SGS MUST conserver l’origine dans la copie principale
- **AND** SGS MUST vérifier une seule contribution conservée après la publication.
