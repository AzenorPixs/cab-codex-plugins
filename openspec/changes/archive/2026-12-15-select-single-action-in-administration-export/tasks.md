## Réalisation

- [x] 1. Afficher les listes indépendantes dans Administration → Export.
- [x] 2. Vérifier le référentiel complet, le fichier unique, l’export combiné et la compatibilité des appels historiques.
- [x] 3. Vérifier la révision active, les conflits, l’aperçu périmé, OpenSpec et la documentation.

## Sous-lot provisoire

Code non attribué.

## Vérifications

- OpenSpec strict a validé le change depuis le worktree pendant la recette TED. Reçu `STAGE-1177-9-openspec`.
- Chromium a vérifié les deux listes et envoyé successivement les requêtes « un prompt et tous les mandats » et « tous les prompts et un mandat ». Un changement de choix efface l’aperçu. Le navigateur a utilisé un catalogue de recette, et les mêmes combinaisons ont été contrôlées auprès de l’API du portail actif.
- L’API active a vérifié les deux combinaisons, le mandat seul, les appels historiques et le refus d’un aperçu périmé. Les écritures isolées confirment les fichiers sélectionnés et la réexécution. Une fixture de paquet a confirmé le maintien du comportement historique pour INDEX.md et son exclusion du nouveau choix unique.
- Le portail actif 4.18.2 a servi la révision Web `d64aa78915823ed149bb0bf61b7b68d7944f5a59009211816b82a1b8ba985312`, avec un schéma PostgreSQL stable. TED a attesté la revue et le report de cette révision.
