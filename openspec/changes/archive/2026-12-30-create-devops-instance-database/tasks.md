## Réalisation

- [x] 1.1 Créer l’Overview administrateur avec les droits existants et la génération du mot de passe.
- [x] 1.2 Créer la base et le rôle sur l’instance sélectionnée, conserver le secret chiffré et protéger les objets existants.
- [x] 1.3 Déclencher la régénération du modèle général puis des relevés des projets si l’inventaire des bases marquées change.
- [x] 1.4 Documenter le nouveau parcours.

## Qualification

- [x] 2.1 Valider OpenSpec, le moteur PostgreSQL et la chaîne de génération.
- [x] 2.2 Vérifier le formulaire sous Chromium et Firefox, qualifier le Web et le runtime actifs sous TED et reporter les sources.

## Preuves

- PostgreSQL isolé, 16 tests, dont succès et échec de création, droits, inventaire et publication du modèle avant actualisation des projets. Reçu CAB 372941727320f1145547e2fe76246af231b572241a744d151ac2c502329f6e14.
- Chromium et Firefox à 390 et 1440 px, reçu CAB e049267d2bb442dd06c07962c149ecc90d3aa376b34a112c45b0a81587b704f7.
- TypeScript, reçu CAB 7d7200fb7c5619d3f74e065c5f8d4321e38e8c463d19e6f69754562c2f04748a.
- OpenSpec strict, reçu CAB c8cd43c3df21044853e3a8913bd056746f09c6c147f04ee22c262cbeae8eb8eb.
- Web et runtime TED actifs puis reportés, empreinte de déploiement 4cbc280a7feebc700b56e18c29080d2b1e44eb82ce44b797573c53ff4855471f. Schéma CAB conservé.

## Cohérence documentaire

- README et DEVELOPMENT_MAP décrivent la création, le drapeau et la génération.
- La spécification system-platform porte l’exception de création sur cab et la cascade des documents.
- PROJECT, TECHNICAL et BUILD décrivent le même cadre et les mêmes interfaces de déploiement. La création n’introduit aucun service, outil ou migration de CAB.
- DEVOPS est produit par le générateur. Sa couverture d’inventaire et son déclenchement ont été testés sans écrire les relevés des projets d’exploitation.
