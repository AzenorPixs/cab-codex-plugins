## ADDED Requirements

### Requirement: Préfixe des messages des agents CAB

Une fois le rattachement effectif et les mandats confirmés par CAB, l’agent direct ou piloté MUST ouvrir ses messages visibles par un seul crochet `[PROMPT - MANDATS]`, avec la procédure qui gouverne l’échange et les mandats confirmés dans l’ordre du reçu, sans doublon. En l’absence de code de prompt, il MUST afficher uniquement les mandats dans le crochet. Le suivi d’un mandat extérieur MUST réserver son affichage à son déclenchement attesté.

#### Scenario: Annoncer une tâche au nom de la procédure active

- **WHEN** la session SCM est rattachée et CAB confirme CAB, GIT, TED et NV
- **THEN** les messages commencent par `[SCM - CAB GIT TED NV]`
- **AND** une procédure consultée par référence ne modifie pas le prompt affiché

#### Scenario: Ajouter un mandat ou suivre une activation hors cycle

- **WHEN** CAB confirme un nouveau mandat ou atteste le déclenchement d’un mandat extérieur après la clôture
- **THEN** l’ajout au RUN apparaît dès le message suivant et le mandat extérieur apparaît uniquement pour son suivi confirmé

### Requirement: Étape du cycle dans les messages de l’agent

Dans un parcours à douze étapes, l’agent MUST faire suivre immédiatement le crochet de `Étape N/12 — Libellé` selon le profil enregistré et le passage concerné. Il MUST annoncer chaque début et retour selon les règles de transition. Dans un parcours sans ce cycle, il MUST omettre l’étape.

#### Scenario: Ouvrir ou reprendre un passage

- **WHEN** CAB ouvre l’Implémentation à l’étape 6 ou confirme un retour vers une étape antérieure
- **THEN** l’agent indique `Étape 6/12 — Implémentation` ou l’étape de retour avec son libellé enregistré

#### Scenario: Communiquer hors du cycle

- **WHEN** CAB confirme un parcours sans cycle à douze étapes ou suit une activation postérieure à la clôture
- **THEN** le crochet est suivi du texte sans indication d’étape

### Requirement: Restitution concise des résultats d’une tâche CAB

Avant la tâche suivante ou le bilan final, l’agent MUST résumer chaque action effectuée et chaque retour CAB observé depuis le dernier bilan en une ligne concise. La ligne MUST commencer par le symbole d’état, puis le crochet et l’étape applicable. L’agent MUST attribuer un retour tardif à sa tâche et à son passage d’origine et expliciter tout état ambigu.

#### Scenario: Signaler les résultats réalisés et ceux qui restent attendus

- **WHEN** une tâche ou une attente de résultats est restituée
- **THEN** la ligne commence par ✅ en cas de réussite attestée, ❌ en cas d’échec connu, ⚠️ en cas de repli, blocage ou effet indéterminé, ou ⏳ en cas d’attente identifiée
- **AND** un repli TED signale sa portée et conserve une seule occurrence de TED dans le crochet
