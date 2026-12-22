## Réalisation

- [x] 1. Créer la table DevOps et collecter les trois inventaires indépendamment.
- [x] 2. Servir les instantanés par l’API et ajouter Système, Paquet et les trois routes.
- [x] 3. Valider OpenSpec, le comportement PostgreSQL, le retour de migration et les parcours Chromium et Firefox.

## Sous-lot normalisé

- `add-devops-system-inventory` · code non attribué · Tâches 1 à 3. Navigation et inventaire système. Le scénario de navigation directe reprend la tâche 2 de `add-devops-navigation` pour les routes ajoutées. Les preuves précédentes restent applicables à la disposition historique et les chemins ajoutés sont à requalifier.

## Qualification du 21 décembre 2026

Le RUN `SCM-DEVOPS-SYSTEM-INVENTORY-20261221` a été repris sur CAB 4.27.12 après ajout de `postgresql:ted:devops`. Le témoin HTTP confirme le Web, le runtime et le schéma de la même opération TED. Le report de la révision active dans le worktree est confirmé.

- Le contrôle CAB 3216 a vérifié la migration et son retour sur PostgreSQL isolé, la reconnexion, le dernier relevé préservé et la distinction entre succès vide et échec. La base du portail a conservé 2 604 paquets APT et une application Flatpak.
- Le contrôle CAB 3217 a utilisé le bundle du portail actif avec une API de recette et a vérifié le menu Paquet et les accès directs dans Chromium et Firefox. La recette a également vérifié le diagnostic d’indisponibilité.
- Sur cet hôte, `opencode --version` renvoie une version précédée de `opencode v`. Le collecteur Github ne reconnaît pas ce préfixe et marque cette source indisponible. Le portail présente ce diagnostic et la collecte des deux autres sources se poursuit.

## Évolution de l’accueil Système

Le scénario « Ouvrir les paquets système » et les mentions du lien historique
« Paquet » sont repris par `add-devops-system-overview` pour qualifier le
libellé « Paquets » et la nouvelle vue. Les routes et la qualification de
collecte ci-dessus restent les références de cet archivage.
