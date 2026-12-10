## Pourquoi

Certains registres GitLab renvoient 404 sur la liste OCI même lorsque l’API
du projet confirme l’absence des références. Des images historiques
n’ont par ailleurs aucun reçu CAB de version du builder.

## Évolution

Compléter la vérification d’absence avec l’inventaire authentifié de la
forge et exploiter les preuves natives du build lorsque leur rattachement
au moteur et au digest est observable. Le code commun couvre tous les
projets et toutes les sessions. Le correctif prolonge les contrats archivés
de réconciliation et de publication GitLab par plateforme.
