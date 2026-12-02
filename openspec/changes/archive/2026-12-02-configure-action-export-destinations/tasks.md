## Réalisation

- [x] 1. Stocker les destinations dans PostgreSQL et vérifier les valeurs par défaut et la reprise de l’ancien réglage.
- [x] 2. Vérifier la répartition des exports, le diff, les conflits et le rattachement de l’aperçu aux destinations.
- [x] 3. Afficher les deux champs et vérifier l’ouverture des dossiers dans Chromium et Firefox.
- [x] 4. Vérifier OpenSpec en mode strict, les cadrages et la cohérence des interfaces.

## Preuves de qualification

- Passage CAB 11, contrôle PostgreSQL isolé 1541. Les quatre scénarios
  couvrent la configuration, les conflits, l’explorateur et le recouvrement
  de deux destinations.
- Contrôle 1542. TypeScript, Vite, Chromium et Firefox vérifient les deux
  champs, les deux dossiers, leur lecture et l’export conjoint.
- Contrôle 1543 sur le canon `action-catalog` en mode strict et validation
  stricte du change. Relecture de README, du journal et de la cartographie.
