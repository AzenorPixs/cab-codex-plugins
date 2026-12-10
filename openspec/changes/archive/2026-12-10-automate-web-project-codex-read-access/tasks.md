# Tâches

## 1. Identités et décision

- [x] 1.1 Stocker le créateur, les associations vérifiées et les révocations de consultation.
- [x] 1.2 Ajouter la confirmation authentifiée et la gestion dans Administration → Projets.

## 2. Attribution

- [x] 2.1 Réconcilier la consultation lors du passage Web à `READY`, de la mise à jour et de l’activation d’une association.
- [x] 2.2 Afficher et résoudre les cas historiques ambigus en conservant les preuves.

## 3. Qualification

- [x] 3.1 Tester la création, le rattrapage, les révocations, la concurrence et les refus DOP, MCP et RUN.
- [x] 3.2 Valider OpenSpec, le rendu et la compilation de l’interface et la cohérence documentaire.

### Sous-lots

- `automate-web-project-codex-read-access-SL01`, code non attribué. Identités et autorité, tâches 1.1 à 1.2.
- `automate-web-project-codex-read-access-SL02`, code non attribué. Attribution et qualification, tâches 2.1 à 3.2. Dépend du premier sous-lot.

Reçus du RUN `SCM-CODEX-WEB-PROJECT-ACCESS-20261210` du 10 décembre 2026. Vérifications PostgreSQL, création Web, rattrapage, concurrence, révocations et contrôles DOP, MCP et RUN sur données de test (2224). Validation stricte OpenSpec et compilation TypeScript/Vite (2225). Rendu Chromium avec activation affichée et formulaire de résolution historique (2226). La publication, l’activation et le cas OpenIDM réel ont leurs propres vérifications.
