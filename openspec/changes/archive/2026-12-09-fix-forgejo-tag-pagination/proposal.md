# Rétablir l’affichage des tags des forges distantes

## Motif

La carte Forgejo de CAB affiche un tiret pour le commit de `main`, bien que son tag `4.0.10` figure dès la première page de l’API. Le dépôt possède 510 tags, ce qui excède les dix pages de 50 parcourues par CAB.

## Modification

Poursuivre la lecture paginée dans une limite de sécurité commune et distinguer un commit sans tag d’une mesure indisponible. Appliquer le même rendu aux cartes Forgejo, GitHub et GitLab. Préserver la dernière liste valide pour le même commit avec une indication d’indisponibilité lorsque la lecture échoue.

## Périmètre

Observation distante, projection existante, ligne Tag des trois cartes et documentation du projet. Aucune migration de schéma ni création ou déplacement des tags pour réparer l’affichage.
