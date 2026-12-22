## Réalisation

- [x] 1. Valider et enregistrer une référence Flathub dans le catalogue CAB.
- [x] 2. Afficher le formulaire à la place du bloc Inventaire Flatpak système.
- [x] 3. Qualifier le moteur, le formulaire, OpenSpec et le portail actif.

Sous-lot `allow-flatpak-catalog-registration`, code non attribué.

## Preuves de qualification

Le candidat TED actif affiche sous le tableau les champs Nom et Nom de
l’application sur Flathub. Le bloc Inventaire Flatpak système a disparu.
Chromium a vérifié la page du portail actif en lecture seule. La route
de catalogue expose la nouvelle opération POST.

La recette Chromium a soumis le formulaire avec une API de recette et
observé la nouvelle ligne ainsi que l’action d’installation distincte.
Les quatre contrôles moteur sur PostgreSQL isolé couvrent la persistance,
les doublons, les références invalides ou absentes et l’indisponibilité
de la source. TypeScript, la syntaxe Python et OpenSpec strict passent.

Reçus STAGE-1260-7-flatpak-registration-web,
STAGE-1260-7-flatpak-registration-engine et
STAGE-1260-7-flatpak-registration-spec.
