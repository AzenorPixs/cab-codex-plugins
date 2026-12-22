## Réalisation

- [x] 1. Persister le catalogue APT et adopter Codex et les dépôts détectés.
- [x] 2. Implémenter les confirmations, recommandations et règles de retrait des liens.
- [x] 3. Exposer les dépôts, leur index et leurs actions confirmées.
- [x] 4. Qualifier les deux tableaux, les formulaires et les fiches.
- [x] 5. Vérifier OpenSpec, le moteur, PostgreSQL et les parcours Web.

Sous-lot `manage-apt-packages-and-repositories-from-devops`, code non attribué.

## Preuves de qualification du 22 décembre 2026

Le reçu `STAGE-1258-15-apt-engine` couvre sept contrôles sur PostgreSQL isolé,
un dépôt signé temporaire et un plan APT incluant une recommandation. Les
cas des paquets liés déjà présents, partagés, nécessaires ou retirables
sont vérifiés. Le contrôle avant dpkg refuse un retrait hors plan.

Le reçu `STAGE-1258-15-apt-web` couvre TypeScript, la compilation et les
parcours Paquets et Dépôts dans Chromium et Firefox sur une API de recette.
Le reçu `STAGE-1258-15-apt-openspec` valide le delta en strict.

La lecture APT de l'hôte Trixie a relevé chatgpt installé en 26.1215.61830,
son dépôt OpenAI actif et son entrée dans l'index. Le RUN qualifie les
mutations en atelier. L'activation de CAB suit le reçu CABU.
