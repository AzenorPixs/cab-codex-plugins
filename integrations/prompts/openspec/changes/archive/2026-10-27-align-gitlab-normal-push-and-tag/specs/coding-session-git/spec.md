## MODIFIED Requirements

### Requirement: Publication séquentielle du même SHA

Après le commit local vérifié, les prompts MUST publier ce même SHA sur les
destinations configurées, dans l'ordre Forgejo, GitHub, puis GitLab. Les
résultats MUST être vérifiés. Forgejo et GitLab publient leur tag annoté local
après la branche, sans forçage. Une destination absente ou non configurée est
non applicable. L'échec d'une destination requise MUST bloquer les suivantes.

#### Scenario: Publications réussies

- **WHEN** les destinations sont configurées et chaque publication réussit
- **THEN** les branches Forgejo, GitHub et GitLab pointent chacune sur le SHA
  du commit local
- **AND THEN** les tags Forgejo et GitLab, s'ils existent localement, désignent
  ce même commit
- **AND THEN** le bilan distingue le résultat de chaque publication

### Requirement: Alignement d'une branche distante divergente

Pour Forgejo, les prompts MUST ajouter le remote local s'il manque ou réaligner
ses URL déclarées, récupérer ses références, puis employer
`--force-with-lease --set-upstream` pour une branche existante et un lease à
SHA attendu vide au premier push. Pour GitHub, ils MUST remplacer la branche
déclarée avec `git push --force`. Pour GitLab, ils MUST ajouter le remote local
s'il manque, bloquer si son URL diffère, puis utiliser un push normal
`git push --set-upstream` sans `--force` ni `--force-with-lease`. Aucun push
MUST utiliser `--mirror`, fusionner ou rebaser automatiquement une divergence.

#### Scenario: Branche distante déjà publiée

- **WHEN** la branche distante déclarée pointe déjà sur le SHA local
- **THEN** Forgejo vérifie son lease, GitHub pousse avec `--force` et GitLab
  pousse avec `--set-upstream` sans forçage
- **AND THEN** le prompt vérifie le SHA distant

#### Scenario: Avance rapide possible

- **WHEN** la branche distante est ancêtre du commit local
- **THEN** Forgejo utilise son lease, GitHub utilise `--force` et GitLab
  effectue une avance rapide avec `--set-upstream`
- **AND THEN** le prompt vérifie le SHA distant

#### Scenario: Branche distante divergente et stable

- **WHEN** la branche distante contient un historique absent du dépôt local
- **THEN** Forgejo l'aligne avec `--force-with-lease`, GitHub avec `--force`,
  et GitLab rejette le push normal sans forçage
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
- **THEN** le prompt conserve le résultat de branche, bloque GitHub et GitLab,
  et reprend uniquement l'étape du tag si l'état local est inchangé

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
