## Édition locale

Réutiliser ActionMarkdown, le POST de la fiche et le contrôle d’empreinte sur disque. Le serveur limite cette édition aux fichiers explicitement admissibles. Les quatre nouveaux fichiers éditables restent des squelettes provisionnés à la création. La synchronisation optionnelle reste propre à AGENTS.md et .gitignore.

L’écriture atomique utilise l’identité du projet et la limite du lecteur. Elle inscrit PROJECT_VERSION si cette valeur est disponible. La projection existante diffuse les métadonnées après écriture.

## Provenance

- edit-distributed-project-templates fournit le parcours d’édition, les droits et la conservation du brouillon lors d’un conflit.
- allow-project-template-customization fournit les protections des écritures locales et l’intégration au catalogue du projet.
- complete-project-template-catalog fournit la convention PROJECT_VERSION.
- add-live-project-template-catalog fournit la projection Electric filtrée par projet.
- fix-project-template-navigation-and-devops-structure fournit les fiches dédiées et la limite de lecture des documents volumineux.
