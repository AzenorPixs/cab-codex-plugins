## 1. Moteurs et disponibilité

- [x] 1.1 Actualisation manuelle APT individuelle et groupée précédée de la mise à jour des index. Actualisation groupée Github et Flatpak.
- [x] 1.2 Échéances indépendantes et persistées, rattrapage et résultats vérifiables.
- [x] 1.3 Aperçus et confirmations groupés, protections de concurrence, reçus par paquet et contrôles ciblés.

## 2. Catalogues et bandeau

- [x] 2.1 Pictogrammes cumulables, fond de ligne et commandes dans les trois catalogues.
- [x] 2.2 Overview de zéro à quatre disponibilités, avec les logos et les destinations correspondantes.

## 3. Qualification

- [x] 3.1 OpenSpec strict, contrôles moteurs et construction TypeScript/Vite.
- [x] 3.2 Qualifier le portail actif, les thèmes en recette et le report TED.
- [x] 3.3 Vérifier le périmètre du dossier d’archivage et la version retenue pour Git.

### Preuves du RUN SCM-DEVOPS-PACKAGE-UPDATES-20261223

- `STAGE-1271-13-openspec` valide le delta en mode strict.
- `STAGE-1271-13-package-engines` valide 25 tests sur PostgreSQL isolé et 100 échéances consécutives.
- `STAGE-1271-14-package-ui-build` valide TypeScript/Vite et les six scénarios Chromium avec une API contrôlée. Les scénarios couvrent la présence et l’absence de mises à jour dans les trois catalogues, le contraste de la ligne, les détails de l’Overview et les quatre entrées du bandeau.
- TED a confirmé la génération Web et Python active et son report en 4.28.6 avec le même schéma. Les trois routes chargent dans le navigateur actif. Les actions administrateur et les mutations sont couvertes en recette, le navigateur actif ne disposant pas d’une connexion administrative.
- CAB consigne la conservation de la version 4.28.6 sous GIT et NV.
