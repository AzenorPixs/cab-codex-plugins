## Why

Une fusion peut requérir un choix explicite sur un chemin expiré. Le worktree sait déjà vérifier cette résolution, alors que le reçu de reprise des réservations exige une fusion automatique.

## What Changes

- Recevoir une résolution explicite pour les seuls chemins expirés en conflit.
- Lier les objets Git de résolution à l’aperçu et au reçu de reprise.
- Revérifier la même résolution et les préimages avant la réacquisition du RUN.
