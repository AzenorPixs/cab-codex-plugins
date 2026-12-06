# Éditeur des modèles distribués

Le découpage et l’éditeur partagés avec Actions conservent les titres source. La vue intégrale reçoit les modifications de sections en cours. Les modèles utilisent les libellés demandés et ne demandent pas de version.

Le service expose les quatre identifiants existants. L’API authentifiée retourne le document et son empreinte. L’écriture administrateur compare cette empreinte sous verrou, puis remplace atomiquement la copie dans l’état privé de CAB. En l’absence de personnalisation, la lecture utilise le modèle du paquet. Une réponse de conflit préserve le brouillon dans l’éditeur.

La recette API couvre les autorisations, les noms admis, la persistance et le conflit. Chromium et Firefox vérifient la navigation, la découpe, les différentes formes d’édition, le rechargement et l’éditeur Actions.
