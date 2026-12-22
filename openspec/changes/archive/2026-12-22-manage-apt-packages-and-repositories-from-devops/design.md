# Catalogue et opérations APT

Le catalogue CAB est persistant. Les sources APT et l'état dpkg de l'hôte font foi pour les observations. CAB détermine les dépôts par URI, suite et provenance de leurs index locaux, relie chaque paquet catalogué à une source et distingue une source inconnue d'un dépôt désactivé. Les définitions DIU restent disponibles à l'état détecté, sans activation à l'installation de CAB.

Le moteur sérialise ses opérations. L'administrateur confirme un plan APT identifié par l'état présenté. Le worker recalcule ce plan avant mutation et observe le résultat après exécution. Le premier relevé de chatgpt reprend l'installation existante et n'attribue aucun paquet lié à CAB.

L'installation explicite inclut les recommandations. Pour une désinstallation, le moteur considère uniquement les paquets liés que CAB a installés et absents avant cette installation. Il vérifie leurs usages à la date de retrait et le plan complet APT, sans purger les données ni lancer un autoremove global.

La gestion des sources utilise une identité stable, les mécanismes APT de signature par dépôt et des écritures contrôlées. L'ajout d'une source exige un index signé validé. Les sources existantes sont relevées avant tout changement et leur configuration est préservée en cas d'échec.
