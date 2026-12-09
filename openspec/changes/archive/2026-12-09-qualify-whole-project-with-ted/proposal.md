# Qualifier l’ensemble des sources du projet avec TED

## Motif

La qualification TED du paquet CAB est liée à des charges utiles particulières. Les commandes, skills et plugins d’agents ainsi que les fichiers du projet absents d’un paquet doivent pouvoir être modifiés et éprouvés ensemble sur l’hôte.

## Évolution

TED peut prendre le worktree isolé du RUN comme candidat complet sur l’hôte. CAB relie ses écritures réservées, sa vue en lecture seule et les résultats des contrôles à la même révision. Le report atteste le candidat dans ce worktree pour le flux de publication existant.

## Périmètre

Le nouveau profil est explicite et utilise un worktree CAB déjà préparé. Les profils de déploiement, de paquet et de catalogue existants conservent leurs parcours. Sous GIT et NV la publication est limitée au change du RUN, avec conservation du numéro de version.
