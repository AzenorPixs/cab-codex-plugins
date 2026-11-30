## MODIFIED Requirements

### Requirement: Publication séquentielle du même SHA

Après le commit local vérifié, les prompts MUST publier ce même SHA sur les
destinations configurées, dans l'ordre Forgejo, GitHub, puis GitLab. Forgejo
MUST publier sa branche déclarée et, si le commit local possède un tag annoté,
ce tag après la branche. GitHub et GitLab MUST conserver leur publication de
branche actuelle. Les SHA distants MUST être vérifiés. Une destination absente
ou non configurée est rapportée comme non applicable. L'échec d'une destination
requise MUST bloquer les suivantes.

#### Scenario: Publications réussies

- **WHEN** les destinations sont configurées et chaque publication réussit
- **THEN** les branches Forgejo, GitHub et GitLab pointent chacune sur le SHA
  du commit local
- **AND THEN** le tag Forgejo, s'il existe localement, désigne ce même commit
- **AND THEN** le bilan distingue le résultat de chaque publication

### Requirement: Alignement d'une branche distante divergente

Pour Forgejo, les prompts MUST vérifier la destination déclarée, créer le
remote local si absent ou réaligner ses URL de récupération et de push sur
`project.env`, puis récupérer ses références. Pour une branche Forgejo
existante, ils MUST employer `git push --force-with-lease --set-upstream`
vers le ref déclaré. Si la branche est absente, ils MUST employer
`--force-with-lease=refs/heads/<BRANCHE_DISTANTE>:` afin de refuser une
création concurrente. Après la réussite de la branche, ils MUST publier le tag
local annoté avec un push sans forçage. Pour GitHub et GitLab, ils MUST
continuer à remplacer la seule branche déclarée avec `git push --force`.
Tous les pushes MUST vérifier le SHA distant ; aucun ne MUST utiliser
`--mirror` ni toucher une autre branche ou un autre tag.

#### Scenario: Branche distante déjà publiée

- **WHEN** la branche distante déclarée pointe déjà sur le SHA local
- **THEN** Forgejo vérifie son lease et GitHub/GitLab poussent la branche
  déclarée selon leur méthode `--force`
- **AND THEN** le prompt vérifie le SHA distant sans republier une autre branche

#### Scenario: Avance rapide possible

- **WHEN** la branche distante est ancêtre du commit local
- **THEN** Forgejo utilise son push protégé avec lease et GitHub/GitLab
  remplacent la branche déclarée par `--force`
- **AND THEN** le prompt vérifie le SHA distant

#### Scenario: Branche distante divergente et stable

- **WHEN** la branche distante contient un historique absent du dépôt local
- **THEN** Forgejo l'aligne avec `--force-with-lease` et GitHub/GitLab avec
  `--force`, sur la seule branche déclarée
- **AND THEN** le prompt vérifie ce SHA avant la destination suivante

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
