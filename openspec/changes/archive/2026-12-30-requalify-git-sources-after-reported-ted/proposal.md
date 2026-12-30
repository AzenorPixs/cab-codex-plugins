## Why

Une avance de la branche cible impose de requalifier le contenu Git. Le routage TED des contrôles de sources exige actuellement que le dépôt et le déploiement aient la même version, y compris après un report déjà attesté.

## What Changes

Utiliser l’atelier Git en lecture seule pour les seuls contrôles locaux du contrat du RUN après un rapprochement d’index attesté. Vérifier les reçus du report avant chaque admission. Conserver le report historique et les contrôles de publication qui le rapprochent du commit.

## Impact

Moteur de routage des contrôles et limitation à la qualification des sources. Le parcours de déploiement et son contrôle de versions restent applicables aux opérations sur l’hôte.
