## Preuves et admission

Sur le même reçu, l’administrateur demande un aperçu authentifié. La release, le commit, le tag, les actifs à conserver et la provenance du paquet doivent concorder. L’aperçu calcule le différentiel d’après l’inventaire actuel et la politique admise. Une nouvelle preuve est exigée si les références ou le différentiel changent avant l’exécution.

Le worker ne publie aucun artefact. Il reprend uniquement les suppressions admissibles et vérifie l’inventaire final. Une interruption après émission protège le reçu. Une reprise ultérieure observe de nouveau GitHub et exclut les assets absents. La vérification terminale reste celle du worker de livraison.

L’archive `reconcile-uncertain-github-debian-release` conserve les scénarios relatifs à la release réellement absente. La présente reprise couvre uniquement la rétention après release confirmée.
