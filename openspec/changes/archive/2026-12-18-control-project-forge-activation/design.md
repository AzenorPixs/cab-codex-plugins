## État et compatibilité

L’éditeur enregistre le réglage de la forge par projet avec la configuration existante. Les installations antérieures conservent leurs forges utilisables. Une cible incomplète ou invalide est à 0, même si son réglage demande l’activation. Une demande explicite d’activation vérifie les paramètres et l’authentification avant l’admission aux opérations CAB. Le réglage est couvert par la révision de l’éditeur.

Les clés publiques `REMOTE_<FORGE>_ENABLED` acceptent les valeurs littérales `0` et `1`. Une valeur absente préserve la compatibilité des configurations utilisables. Ces clés ne contiennent aucun secret.

## Sélection des cibles

Les listes collectives omettent les forges à 0. Une opération directe sur une forge à 0 s’arrête avant un accès distant. Les tâches différées et les reprises contrôlent l’état courant. Un changement de réglage rend obsolète la préparation d’un nouvel effet distant. Un effet déjà émis conserve son reçu.

La projection affiche l’état effectif et omet les observations distantes des forges à 0. La carte et l’Overview restent disponibles pour modifier les réglages.
