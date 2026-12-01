## 1. Écoute réseau et administration

- [x] 1.1 Configurer l’écoute TCP et conserver le socket Unix.
- [x] 1.2 Enregistrer et valider l’adresse et le port dans l’administration.
- [x] 1.3 Documenter et vérifier les valeurs par défaut, le changement de port,
  la restriction d’adresse et le maintien des contrôles Web.

## Sous-lots normalisés

Code non attribué. L’unité d’écoute et d’administration couvre 1.1 à 1.3.
Elle utilise le service et le stockage de configuration existants. La validation
combine OpenSpec, le contrôle du service isolé et la recette Web.

Validé le 1 décembre 2026 dans le RUN CAB-NETWORK-LISTENER-20261201.
Une instance isolée a confirmé la persistance JSON, le redémarrage sur le
port choisi, le contrôle d’hôte et CSRF, la restriction d’adresse et le socket
Unix. Le banc réseau isolé a confirmé TCP 8790 en IPv4 et IPv6. TypeScript,
Vite, Chromium et Firefox ont vérifié le formulaire, et OpenSpec a validé
le delta et le canon avant archivage (reçu STAGE-987-7-network-openspec).
