## Réalisation

- [x] 1. Ajouter le catalogue, les relevés et la persistance des reçus Flatpak.
- [x] 2. Implémenter les opérations système ciblées et les contrôles d'admission.
- [x] 3. Afficher le tableau Flatpak autonome et ses actions.
- [x] 4. Qualifier la migration, les opérations et les parcours Web.
- [x] 5. Vérifier la cohérence documentaire et préparer l'archivage.

Sous-lot `manage-flatpak-packages-from-devops`, code non attribué.

## Preuves de qualification du 22 décembre 2026

Le RUN `SCM-DEVOPS-FLATPAK-PACKAGES-20261222` a vérifié six cas moteur
et le retour de migration PostgreSQL isolé (`STAGE-1256-12-flatpak-engine`).
Le parcours Chromium et Firefox couvre le tableau, la recherche,
l'actualisation et la désinstallation confirmée avec reçu sur une API de
recette (`STAGE-1256-12-flatpak-web`). OpenSpec strict est validé
(`STAGE-1256-12-openspec`).

Le client Flatpak système identifie NotepadNext sur la branche stable et
Flathub retourne la référence stable de Postman. Les commandes de mutation
ont été vérifiées sur un client simulé dans l'atelier. La livraison demandée
est une publication Git à version constante.
