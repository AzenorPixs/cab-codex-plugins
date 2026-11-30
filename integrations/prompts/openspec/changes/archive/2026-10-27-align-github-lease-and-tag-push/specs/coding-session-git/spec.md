## MODIFIED Requirements

### Requirement: Publication séquentielle du même SHA

Après le commit local vérifié, les prompts MUST publier ce même SHA sur les
destinations configurées dans l'ordre Forgejo, GitHub, puis GitLab. Les
résultats MUST être vérifiés. Forgejo, GitHub et GitLab publient leur tag
annoté local après la branche, sans forçage du tag. Une destination absente ou
non configurée est non applicable ; l'échec d'une destination requise MUST
bloquer les suivantes.

#### Scenario: Publications réussies

- **WHEN** les destinations sont configurées et chaque publication réussit
- **THEN** les branches Forgejo, GitHub et GitLab pointent chacune sur le SHA
  du commit local
- **AND THEN** les tags distants publiés désignent le même commit local
- **AND THEN** le bilan distingue le résultat de chaque publication

### Requirement: Alignement d'une branche distante divergente

Forgejo MUST ajouter le remote local s'il manque ou réaligner ses URL déclarées,
récupérer ses références, puis employer `--force-with-lease --set-upstream`
et un lease à SHA attendu vide au premier push. GitHub MUST ajouter le remote
local s'il manque, bloquer si son URL diffère, récupérer ses références, puis
employer `--force-with-lease --set-upstream`. GitLab MUST ajouter le remote
local s'il manque, bloquer si son URL diffère, puis employer le push normal
`--set-upstream` sans `--force` ni `--force-with-lease`. Les tags sont poussés
séparément sans forçage. Aucun push MUST utiliser `--mirror`, fusionner ou
rebaser automatiquement une divergence.

#### Scenario: Branche distante déjà publiée

- **WHEN** la branche distante déclarée pointe déjà sur le SHA local
- **THEN** Forgejo et GitHub vérifient leur lease et GitLab pousse sans forçage
- **AND THEN** le prompt vérifie le SHA distant

#### Scenario: Avance rapide possible

- **WHEN** la branche distante est ancêtre du commit local
- **THEN** Forgejo et GitHub utilisent leur push protégé avec lease, et GitLab
  effectue une avance rapide avec `--set-upstream`
- **AND THEN** le prompt vérifie le SHA distant

#### Scenario: Branche distante divergente et stable

- **WHEN** la branche distante contient un historique absent du dépôt local
- **THEN** Forgejo et GitHub utilisent `--force-with-lease`, tandis que GitLab
  rejette le push normal sans forçage
- **AND THEN** le prompt vérifie le SHA ou bloque le fournisseur concerné

#### Scenario: Remote Forgejo absent ou désaligné

- **WHEN** le remote local Forgejo déclaré n'existe pas ou que ses URL
  diffèrent de `project.env`
- **THEN** le prompt l'ajoute ou réaligne uniquement ses URL locales de fetch
  et de push, puis les vérifie

#### Scenario: Branche Forgejo existante

- **WHEN** la branche Forgejo déclarée existe au moment du fetch
- **THEN** le prompt la publie avec `--force-with-lease --set-upstream`
- **AND THEN** il vérifie qu'elle pointe sur le SHA local

#### Scenario: Premier push Forgejo

- **WHEN** la branche Forgejo déclarée est absente au moment du push
- **THEN** le prompt utilise un lease avec SHA attendu vide
- **AND THEN** une création concurrente fait échouer le push sans écraser la branche

#### Scenario: Tag annoté Forgejo

- **WHEN** la branche Forgejo a été publiée et le commit local possède un tag annoté
- **THEN** le prompt pousse le ref `refs/tags/<TAG>` sans forçage
- **AND THEN** il vérifie que le tag distant désigne le SHA local

#### Scenario: Lease Forgejo refusé

- **WHEN** la branche Forgejo change après le fetch
- **THEN** le lease refuse le push et bloque Forgejo et les destinations suivantes

#### Scenario: Tag Forgejo en échec après la branche

- **WHEN** la branche Forgejo a été publiée mais le push du tag échoue
- **THEN** le prompt conserve le résultat de branche, bloque les destinations
  suivantes et reprend uniquement l'étape du tag si l'état local est inchangé

#### Scenario: Remote GitLab absent ou désaligné

- **WHEN** le remote GitLab nommé est absent
- **THEN** le prompt l'ajoute avec l'URL déclarée et vérifie cette URL
- **WHEN** le remote GitLab existe mais son URL diffère
- **THEN** le prompt bloque sans la réaligner

#### Scenario: Branche GitLab et tag

- **WHEN** la branche GitLab est configurée et le push normal réussit
- **THEN** le prompt la pousse avec `--set-upstream` sans forçage
- **AND THEN** il pousse séparément le tag annoté sans forçage et vérifie son SHA pelé

#### Scenario: Divergence ou tag GitLab en échec

- **WHEN** le push normal de branche est rejeté, ou le push du tag échoue après
  la réussite de la branche
- **THEN** le prompt ne force ni ne fusionne la branche ; il conserve les
  résultats acquis et bloque la clôture jusqu'à reprise de l'étape échouée

#### Scenario: Remote GitHub absent ou désaligné

- **WHEN** le remote GitHub nommé est absent
- **THEN** le prompt l'ajoute avec l'URL déclarée
- **WHEN** le remote GitHub existe mais son URL diffère
- **THEN** le prompt bloque sans la réaligner

#### Scenario: Branche GitHub et tag

- **WHEN** le push de branche GitHub et le commit local sont vérifiés
- **THEN** le prompt publie la branche avec `--force-with-lease --set-upstream`
- **AND THEN** il pousse séparément le tag annoté sans forçage et vérifie son SHA pelé

#### Scenario: Lease GitHub refusé

- **WHEN** la branche GitHub change après le fetch
- **THEN** le lease refuse le push et bloque GitHub et les destinations suivantes

#### Scenario: Tag GitHub en échec après la branche

- **WHEN** la branche GitHub est publiée mais le tag échoue
- **THEN** le prompt conserve le résultat de branche, bloque GitLab et reprend
  uniquement le tag si le commit local est inchangé
