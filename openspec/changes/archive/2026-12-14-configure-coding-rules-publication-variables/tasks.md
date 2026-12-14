## Réalisation

- [x] 1. Créer la table de modèles et adapter la lecture, la révision et l’enregistrement de CODING_RULES.md.
- [x] 2. Réduire le panneau Markdown et ajouter le champ par section de langage.
- [x] 3. Qualifier les valeurs initiales, la reprise de l’état local, la persistance, les droits, les conflits et le repli PostgreSQL.
- [x] 4. Qualifier Chromium et Firefox sur le service actif, vérifier la vue intégrale et les autres éditeurs, puis contrôler OpenSpec et la documentation.

## Sous-lot provisoire

`configure-coding-rules-publication-variables` · code non attribué · Tâches 1 à 4. La recette TED exige le service actif avec un adaptateur Web et PostgreSQL capable de vérifier le retour arrière. Les preuves attendues sont les reçus de recette API, PostgreSQL, Chromium, Firefox et OpenSpec. Les critères hérités et l’origine des preuves sont référencés dans le design.

## Preuves de validation

- `STAGE-1161-9-templates-frontend` : Chromium et Firefox vérifient la demi-hauteur, le défilement, les cinq listes, leur envoi à l’enregistrement et la vue intégrale sur les ressources Web TED.
- `STAGE-1161-9-templates-postgresql` : deux tests réussis sur PostgreSQL isolé. Le contrôle applique puis inverse la migration Django. L’API du service actif a confirmé les cinq valeurs et refusé l’écriture sans droit ainsi que la révision périmée.
- `STAGE-1161-9-templates-openspec` : change valide en mode strict et canon `system-platform` valide. Le contrôle strict global a signalé des avertissements sur quatre spécifications identiques à leur état de référence.
- Le reçu TED `REPORTED` confirme le report des sept fichiers qualifiés. Le modèle du paquet reste la source initiale, les titres et les autres modèles sont couverts par leurs comportements existants. BUILD.md et README.md documentent les changements de stockage et d’usage.
