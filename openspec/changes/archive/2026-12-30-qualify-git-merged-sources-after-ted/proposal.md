## Why

Une fusion Git peut modifier un fichier déjà reporté sous TED. La preuve du déploiement historique reste valide pour ses octets et les sources fusionnées exigent leur propre constat.

## What Changes

Admettre une preuve Git par chemin sur demande explicite. CAB relie les blobs des reçus de rapprochement aux octets historiques et aux contrôles de sources du RUN. Il vérifie la même empreinte sur le commit publié.

## Impact

L’admission, l’indexation et la clôture du RUN réutilisent les reçus CAB. Le déploiement et son reçu TED restent intacts.
