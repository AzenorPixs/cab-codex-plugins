## MODIFIED Requirements

### Requirement: Mise à jour de l’hôte indépendante du change
La clôture du RUN MUST dépendre des preuves du change et de la publication. CABU MUST rester indépendant du cycle. Le système MUST conserver la version et l’autorité du mandat explicite de mise à jour. Après la clôture et l’archivage, il MUST transmettre une demande idempotente à cab-update.service pour le paquet attesté. L’appel explicite cab update reste disponible.

#### Scenario: Livraison CAB avant mise à jour locale
- **WHEN** toutes les validations et preuves de publication sont présentes mais CABU n’a pas démarré
- **THEN** le RUN peut clôturer et être archivé. La mise à jour ne modifie pas son reçu.

#### Scenario: Historique d’activation
- **WHEN** une ancienne étape contient une action émise par la mise à jour de l’hôte
- **THEN** l’Overview des étapes masque l’action CABU et conserve les preuves historiques.

#### Scenario: Mise à jour automatique explicitement autorisée

- **WHEN** une livraison directe de CAB porte `post_close_cabu=true` et une preuve de publication du paquet, et que le RUN est clôturé
- **THEN** CAB archive la session si nécessaire puis crée une seule demande système, attachée au SHA-256 du paquet attesté
- **AND** un reçu déjà présent est conservé après redémarrage
- **AND** une divergence du paquet interdit son installation
- **AND** en l’absence du mandat ou des preuves le service ne demande aucune installation

#### Scenario: Livraison sélectionnée par le sceau avec une autre révision

- **WHEN** la clôture sélectionne la preuve authentifiée d’une livraison alors que les révisions de clôture et de publication diffèrent
- **THEN** CAB MUST réutiliser cette preuve pour admettre le reçu CABU du RUN avec l’empreinte du paquet attesté
- **AND** un ancien refus de vérification doit pouvoir être réévalué avant la première admission du même reçu, sans rejouer la livraison
- **AND** un reçu déjà admis, un paquet divergent ou une preuve insuffisante garde ses protections.
