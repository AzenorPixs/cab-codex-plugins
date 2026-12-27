## 1. Moteur et tableau APT

- [x] 1.1 Borner les entrées PostgreSQL et conserver les états et reçus préexistants.
- [x] 1.2 Rétablir Éditer et Actualiser sur chaque variante, avec les protections du catalogue.
- [x] 1.3 Vérifier les variantes 17, les liens obligatoires et les actualisations sans mutation de paquets.

## 2. Interfaces

- [x] 2.1 Classer les trois moteurs avant pagination par Application / Paquet.
- [x] 2.2 Vérifier les quatre blocs, le titre des serveurs installés et le lien partagé avec le logo.
- [x] 2.3 Qualifier les vues et le runtime du portail actif via TED.

## Qualification

- 24 tests APT réussis avec PostgreSQL isolé. L’édition vérifie la révision, le lien psql obligatoire et l’identité de chaque provenance. L’actualisation ne déclenche aucune mutation de paquets.
- OpenSpec strict, TypeScript et construction Web réussis. Chromium et Firefox vérifient les cinq entrées APT, les quatre blocs, les liens, le titre mis en évidence, les deux colonnes et le chemin PostgreSQL 16 sans retour à la ligne, ainsi que le tri des trois moteurs. Le navigateur utilise une API de recette.
- Génération Web et runtime actifs attestés puis reportés via TED. Aucun paquet PostgreSQL de l’hôte n’a été installé ni retiré.
