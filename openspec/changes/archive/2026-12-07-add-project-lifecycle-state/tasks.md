# Tâches

## 1. Contrat et stockage

- [x] 1.1 Intégrer le parcours du projet et ses preuves au protocole CAB distribué.
- [x] 1.2 Ajouter la colonne PostgreSQL et synchroniser la déclaration filtrée via Electric.
- [x] 1.3 Permettre l’initialisation conjointe CAB–LLM avec preuves actuelles et écriture conditionnelle.

## 2. Affichage et qualification

- [x] 2.1 Afficher l’état après la version et l’Overview bilingue avec l’état courant mis en évidence.
- [x] 2.2 Vérifier le contrat OpenSpec, le stockage, l’initialisation, la concurrence et le rendu synchronisé.

### Sous-lots

- `add-project-lifecycle-state-SL01`, code non attribué. Contrat, stockage et décision conjointe. Tâches 1.1 à 1.3. Critères dans les deltas.
- `add-project-lifecycle-state-SL02`, code non attribué. Affichage et qualification. Tâches 2.1 et 2.2. Dépend du premier sous-lot.

Preuves du 7 décembre 2026 dans le RUN `SCM-PROJECT-STATE-20261207`.
Les reçus `project-state-python-proof` et
`project-state-postgres-electric-live` couvrent stockage, concurrence et
projection réelle. Le reçu `project-state-chromium-dialog` couvre le rendu
et l’actualisation avec une trame Electric contrôlée. Les reçus
`project-state-typescript` et `project-state-python-compile` couvrent la
compilation. Le delta OpenSpec a passé la validation stricte.
