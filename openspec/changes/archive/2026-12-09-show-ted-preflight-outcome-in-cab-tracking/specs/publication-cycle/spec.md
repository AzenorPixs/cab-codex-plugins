## MODIFIED Requirements

### Requirement: Préfixe des messages des agents CAB

Une fois le rattachement effectif et les mandats confirmés par CAB, l’agent direct ou piloté MUST ouvrir ses messages visibles par un seul crochet `[PROMPT - MANDATS]`, avec la procédure qui gouverne l’échange et les mandats confirmés dans l’ordre du reçu, sans doublon. En l’absence de code de prompt, il MUST afficher uniquement les mandats dans le crochet. Le suivi d’un mandat extérieur MUST réserver son affichage à son déclenchement attesté.

#### Scenario: Annoncer une tâche au nom de la procédure active

- **WHEN** la session SCM est rattachée et CAB confirme CAB, GIT, TED et NV
- **THEN** les messages commencent par `[SCM - CAB GIT TED NV]`
- **AND** une procédure consultée par référence ne modifie pas le prompt affiché

#### Scenario: Ajouter un mandat ou suivre une activation hors cycle

- **WHEN** CAB confirme un nouveau mandat ou atteste le déclenchement d’un mandat extérieur après la clôture
- **THEN** l’ajout au RUN apparaît dès le message suivant et le mandat extérieur apparaît uniquement pour son suivi confirmé

#### Scenario: Préfixe dès le premier message après un refus TED

- **WHEN** CAB retourne un refus attesté du prévol TED
- **THEN** la ligne qui annonce le refus et les messages suivants omettent TED du crochet et conservent les autres mandats dans l’ordre confirmé.
- **AND** la demande initiale et le reçu restent dans l’historique du RUN. Un verdict en attente ou indéterminé ne déclenche aucun retrait.

### Requirement: Restitution concise des résultats d’une tâche CAB

Avant la tâche suivante ou le bilan final, l’agent MUST résumer chaque action effectuée et chaque retour CAB observé depuis le dernier bilan en une ligne concise. La ligne MUST commencer par le symbole d’état, puis le crochet et l’étape applicable. L’agent MUST attribuer un retour tardif à sa tâche et à son passage d’origine et expliciter tout état ambigu.

#### Scenario: Signaler les résultats réalisés et ceux qui restent attendus

- **WHEN** une tâche ou une attente de résultats est restituée
- **THEN** la ligne commence par ✅ en cas de réussite attestée, ❌ en cas d’échec connu, ⚠️ en cas de repli, blocage ou effet indéterminé, ou ⏳ en cas d’attente identifiée
- **AND** la ligne de repli TED indique le motif du reçu et la portée du repli.

#### Scenario: Verdict du prévol TED

- **WHEN** CAB atteste l’acceptation ou le refus du prévol TED
- **THEN** le suivi du RUN présente une action « Prévol TED » au passage d’initialisation, sans doublon si le reçu est relu.
- **AND** l’agent affiche immédiatement une ligne « Prévol TED » avant la tâche suivante, avec le résultat et, en cas de repli, le motif et la cible des essais.
