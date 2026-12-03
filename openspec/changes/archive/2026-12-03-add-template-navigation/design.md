# Routes et sections des modèles

La page Modèles reprend la disposition Projets et conserve sa colonne latérale sur les huit fiches. Le routeur Django accepte les URL exactes des fiches, y compris les noms avec un point. Une API GET authentifiée associe quatre identifiants fixes aux fichiers de `/usr/share/cab/templates/`. Les erreurs de lecture ou un identifiant inconnu sont signalés sans exposer de chemin système.

Les titres Markdown sont analysés comme dans Actions. Le menu montre les groupes de titres et leurs sous-sections. Les titres de blocs de commentaires de `.gitignore` servent de sections plates. La sélection affiche le texte source de la section en lecture seule.
