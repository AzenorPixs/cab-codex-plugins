# Tâches

- [x] 1. Importer les 776 licences standard de Forgejo 16.0.2. Vérifier la correspondance des noms et des textes avec la révision source.
- [x] 2. Distribuer le catalogue et les cinq nouveaux modèles. Servir les textes à la demande dans le portail authentifié.
- [x] 3. Mettre à jour la navigation et la redirection. Afficher les boutons alphabétiques et l’overview en lecture seule.
- [x] 4. Vérifier la concordance du catalogue avec l’API du portail actif et les interactions sur Chromium et Firefox.
- [x] 5. Reporter la révision TED qualifiée.

## Preuves

Les 776 textes proviennent de la révision Forgejo `d7471ea487788c5d6f711a61436a45bf47601948`. Chaque blob a été vérifié avant l’écriture UTF-8 et LF. Le témoin du portail atteste la révision Web et Python, avec une empreinte PostgreSQL stable. L’API authentifiée renvoie les 776 noms et les textes intégraux de WTFPL, MIT et Apache-2.0. Le chemin statique du lot interne renvoie 404.

La recette Chromium à 505 px et Firefox à 1 188 px vérifie la redirection, les 776 boutons sans extension, l’ordre alphabétique, le retour à la ligne sans défilement horizontal, l’overview WTFPL et la restitution du focus. Elle utilise les ressources réellement servies par CAB et un relais de lecture local pour l’API authentifiée.
