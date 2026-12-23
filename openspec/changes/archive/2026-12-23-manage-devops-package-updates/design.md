## Décisions

- Utiliser les catalogues complets de CAB pour la disponibilité. La recherche et la pagination restent des paramètres de présentation.
- Conserver les états installés et afficher la disponibilité avec un pictogramme, un libellé et un fond de ligne distinct. Flatpak compare les révisions.
- Préparer et confirmer le plan côté serveur. Les mises à jour réutilisent les validations et reçus propres à chaque moteur. Une mutation APT utilise une simulation de l’ensemble des cibles et expose les dépendances avant confirmation. Toute mutation se limite aux cibles gérées et aux changements de dépendances prévus.
- Conserver en PostgreSQL les échéances indépendantes des trois moteurs. Le cycle de service existant traite les échéances dépassées et les demandes manuelles. Les dernières observations valides restent visibles après un échec.
- Utiliser le même aperçu groupé dans le catalogue et depuis le bandeau. La ligne CAB ouvre le job système existant.
- Le déploiement TED qualifie le Web et le runtime Python actifs. La restauration du candidat ne restaure pas l’état de paquets déjà modifié par une action administrateur confirmée. La recette de mutations emploie des commandes contrôlées.

## Provenance

La présentation reprend les scénarios du change `align-devops-package-pages-with-cab`. Les confirmations et relevés réutilisent les protections de `manage-apt-packages-and-repositories-from-devops`, `reconcile-interrupted-apt-package-receipts`, `manage-github-packages-from-devops`, `refresh-devops-github-package-metadata` et `manage-flatpak-packages-from-devops`. La comparaison Flatpak et le périmètre du catalogue respectent `allow-flatpak-catalog-registration`. Le parcours préserve la navigation et les révisions de `edit-devops-package-metadata-and-home`, la synthèse de `move-devops-package-summary-to-packages` et les relevés de `add-devops-system-inventory`. Le scénario de clic direct du canon, introduit par `align-packaged-integration-versions`, devient un scénario de consultation puis de sélection de CAB. Ces archives conservent leurs tâches, preuves et fonctionnalités propres.
