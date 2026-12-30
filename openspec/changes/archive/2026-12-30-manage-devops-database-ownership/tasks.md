## Réalisation

- [x] 1.1 Rendre le rôle dédié propriétaire à la création et afficher ses droits.
- [x] 1.2 Ajouter le transfert de propriété et permettre la bascule DevOps dans Éditer sur les bases admissibles.
- [x] 1.3 Permettre la suppression confirmée des bases ordinaires et expliquer la protection des bases système et marquées.
- [x] 1.4 Documenter les droits et les protections du parcours.

## Qualification

- [x] 2.1 Vérifier PostgreSQL, l’inventaire, la cascade de génération et OpenSpec.
- [x] 2.2 Vérifier le formulaire sous Chromium et Firefox, contrôler TypeScript, qualifier puis reporter la révision active TED.

## Preuves

- PostgreSQL isolé, 16 tests. Propriété à la création, transfert, protections, suppression confirmée, drapeaux et inventaire vérifiés. Reçu CAB fae0d01dd3a804c9f0b11d6124819a795af42891a9675ef550a7b7e9444b5af8.
- Chromium et Firefox à 390 et 1440 px, reçu CAB 9e3b26b730f87a86042421141fb18796e446537eac0a50d61af0ef812df2e4a2.
- TypeScript, reçu CAB c75ec51c32fccca6a045ccfdc6d6003cb1f9fab1eb1ca47de969b47133ecae02.
- OpenSpec strict, reçu CAB b7bdc9b91583b044c14e608b29ee895ad92f0726bc8877644ff32dac3b8b17d0.
- TED a vérifié le portail et le runtime actifs puis reporté la révision, empreinte 4c73dff8eb9d91b83b7eefa6467367aa9a1d23969549b5e5f872739f830cc499. Schéma CAB conservé.

## Cohérence documentaire

- README et DEVELOPMENT_MAP couvrent la création avec propriétaire et la gestion des bases ordinaires et protégées.
- OpenSpec porte les gardes respectives de la propriété, de l’inventaire et de la suppression.
- PROJECT, TECHNICAL et BUILD décrivent le même cadre et les mêmes interfaces de déploiement. Aucun nouveau service, outil ni migration de CAB.
- DEVOPS est produit par CAB. Les essais ont vérifié l’ajout et le retrait dans l’inventaire et l’utilisation de la nouvelle référence par les relevés projet.
