## Contexte

Le lecteur commun dispose déjà d’un correctif de traversée décrit dans
`fix-ted-preflight-directory-traversal`. Le moteur utilise aussi des copies de
déploiement extérieures à la racine d’écriture, dont la copie du paquet CAB.
Le couplage entre paquet installé et copie admise empêche une vérification
après une mise à jour normale.

## Décisions

- Utiliser le lecteur commun sous l’identité effective, sans droit de listage
  supplémentaire et avec les mêmes contrôles sur les fichiers.
- Résoudre la racine du report avec l’autorité Git du RUN, contrôler son identité
  ainsi que ses réservations et relire le résultat dans cette même racine.
- Pour chaque copie de paquet, vérifier le manifeste, l’inventaire et les
  empreintes d’admission, ainsi que l’état attendu des fichiers modifiés.
  Réutiliser la preuve du payload et les empreintes des fichiers réservés
  conservées dans les dossiers TED existants.
- La requalification du candidat exige des vérifications fraîches sur la
  révision courante. La clôture distingue la référence de la copie et
  la version hôte vérifiée selon la politique du RUN.

## Validation

Recettes sur un atelier à parents traversables, deux racines de report et un
candidat de paquet déjà admis. Couvrir les divergences et les refus attendus,
puis qualifier le paquet publié et sa mise en service.
