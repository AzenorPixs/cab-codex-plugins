## 1. Catalogue et moteur APT

- [x] 1.1 Ajouter les variantes et observer versions, provenance, clients et clusters.
- [x] 1.2 Confirmer activation, installation, mise à jour, changement de provenance et retrait avec reçus idempotents.
- [x] 1.3 Qualifier les transitions et la conservation des données sur Trixie isolé.

## 2. Page DevOps

- [x] 2.1 Afficher les blocs ordonnés et le bloc unique PostgreSQL 17 avec choix Debian/PGDG.
- [x] 2.2 Raccorder les Overviews, le rafraîchissement et les informations locales.
- [x] 2.3 Vérifier l’accessibilité et qualifier le portail actif via TED.

## Qualification

- Parcours nominaux et refus du moteur APT exercés sur PostgreSQL isolé dans 22 tests.
- Index PGDG, signature et empreinte du paquet vérifiés. Une ligne témoin a été lue sur le même cluster jetable après Debian → PGDG → Debian avec les binaires 17.12 des deux sources. La recette de retrait contrôle le plan APT sans exécuter de retrait système.
- Validation OpenSpec stricte, TypeScript, construction Vite et Chromium/Firefox réussis. Les mutations navigateur ont utilisé des réponses de recette.
- Runtime et bundle actifs attestés par TED, puis sources reportées à l’empreinte du candidat qualifié. Aucun paquet PostgreSQL de l’hôte n’a été modifié.
