# Gestion Flatpak dans CAB

Le catalogue initialise NotepadNext et Postman avec leurs identifiants Flathub. Le worker relève l'état installé et la version distante par référence complète en portée système et conserve les derniers résultats valides par source. Une opération cible une seule référence. Le client et le remote existants sont des prérequis. Une installation d'une autre branche, architecture ou provenance n'est pas adoptée.

L'API porte les droits de lecture et les confirmations administrateur. Elle met en file une intention liée à l'état affiché et à un identifiant de requête. Le worker constate l'état réel avant et après l'opération. Les travaux interrompus après admission restent protégés jusqu'à réconciliation par observation.

Le tableau Flatpak possède sa propre API et ses propres composants. Les contrôles reprennent la recherche, la pagination, la fiche et les états d'action de Github. Le relevé système reste consultable indépendamment du catalogue géré.

La migration PostgreSQL ajoute une table dédiée. Le retour de migration retire uniquement cette table. Les opérations Flatpak sont déclenchées séparément après confirmation et ne font pas partie de la migration.
