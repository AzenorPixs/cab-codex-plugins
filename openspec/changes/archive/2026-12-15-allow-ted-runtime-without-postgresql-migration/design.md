## Contrat

Le plan approuvé conserve son identité et ses empreintes de fichiers. Un plan sans migration porte une migration nulle et une liste vide d’opérations. Les fichiers de migration lui sont interdits. L’adaptateur compare l’empreinte runtime attendue et l’empreinte PostgreSQL observée aux valeurs enregistrées.

Les transitions existantes continuent de protéger la cible jusqu’à preuve de l’application ou de la restauration. Le mode sans migration observe le schéma et ne modifie aucun objet PostgreSQL. Le parcours de migration conserve ses contrôles spécifiques.
