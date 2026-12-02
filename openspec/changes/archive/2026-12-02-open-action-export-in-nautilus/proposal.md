# Ouvrir les dossiers d’export dans Nautilus

## Pourquoi

L’icône des destinations d’export ouvre actuellement une vue filtrée de CAB.
Sur la Debian de CAB, elle doit ouvrir le dossier correspondant dans Nautilus.

## Rapport OpenSpec

Aucun change actif ne couvre le correctif. L’archive
`2026-12-02-configure-action-export-destinations` forme un périmètre cohérent
avec le correctif. Elle contient les deux destinations, leur configuration,
l’export et les commandes d’ouverture. Le remplacement intègre ses quatre
tâches, ses preuves et son rapport SGS avec provenance. La validation de
l’ouverture est rouverte sur Nautilus.

Le développeur valide le retrait de cette seule archive après archivage du
remplacement, vérification de la couverture et conservation des statistiques.
Les archives `add-action-catalog` et `purge-action-catalog-trash` couvrent
aussi l’import, la navigation, la purge et les intégrations. Leur couverture
dépasse ce remplacement. Le canon `action-catalog` garde leurs fonctions.

## Changements

- Conserver les destinations par famille dans PostgreSQL et l’aperçu d’export.
- Ouvrir Nautilus par une autorisation à usage unique et un lanceur local.
- Créer le dossier par défaut au premier clic s’il manque.
- Qualifier le lancement natif, les permissions et les parcours navigateur.
