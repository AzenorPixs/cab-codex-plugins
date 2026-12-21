# Inventaire système

La barre horizontale de Système propose Paquet après Maison. Paquet et ses sous-pages affichent les entrées APT, Github et Flatpak dans cet ordre. La branche Flatpak partage les mêmes composants et sélectionne Système dans la colonne latérale. L’accès `/devops/flatpak` mène à la page Flatpak.

Un instantané par catégorie conserve les identifiants, les versions observées, la source et la date du relevé. L’état de la dernière tentative distingue une collecte réussie, une source indisponible et l’absence de collecte initiale. La collecte est locale et périodique. APT utilise dpkg, Github observe les installations système du catalogue DIU et Flatpak interroge uniquement les applications système. Un échec conserve l’instantané précédent de cette catégorie. L’API authentifiée lit uniquement PostgreSQL.

La migration crée une table indépendante. La qualification vérifie le retour au schéma initial, la collecte sur PostgreSQL, l’indisponibilité d’une source et les parcours du portail dans Chromium et Firefox.
