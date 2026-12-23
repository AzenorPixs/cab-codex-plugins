## Réalisation

- [x] 1. Ajuster l’espace avant les onglets APT en ciblant la seule barre du catalogue.
- [x] 2. Comparer les trois catalogues dans Chromium à 390 et 1440 px et vérifier au clavier les panneaux Paquets et Dépôts.
- [x] 3. Valider le change OpenSpec et mettre à jour la cartographie.

## Preuves

La reprise protégée `APT-RESUME-ATTESTED-WORKTREE-ACCESS-20261223` a
rouvert le passage de Vérifications du même RUN sur CAB 4.28.8. Les reçus
`STAGE-1274-9-package-pages-web` et `STAGE-1274-9-openspec-strict` sont
réussis. Chromium mesure 0 px entre le bord inférieur du titre et le bord
supérieur des onglets APT ou du tableau Github et Flatpak, à 390 et
1 440 px. Les touches directionnelles activent les panneaux Dépôts et
Paquets. Le contrôle utilise le frontend candidat et des données de catalogue
contrôlées dans l’atelier du RUN.
