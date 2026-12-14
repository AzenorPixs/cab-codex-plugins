# Conception

- Le contrôleur distingue la lecture du témoin actif et l’admission du candidat. Le témoin recoupe les empreintes des fichiers réellement chargés et du schéma PostgreSQL utilisé.
- La cible CAB intégrée peut utiliser le fournisseur déclaratif livré. La déclaration administrative d’un candidat lie projet, RUN, génération, fichiers exacts, migration et opérations additives bornées. Le contrôleur conserve l’identifiant du fournisseur et le reçu par opération.
- Le calcul de l’état attendu exécute la migration dans une transaction PostgreSQL annulée. La mise en service applique la même opération sur la base de l’hôte. L’inverse ne touche que les objets créés et conserve la protection si des données apparues dans le candidat seraient perdues.
- Le report reste conditionné à la correspondance de la révision Web, du runtime, du schéma et du témoin actif. L’observation de statut reprend la même opération après une interruption.
