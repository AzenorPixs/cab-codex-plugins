# Tâches

- [x] 1. Choisir le Dockerfile dans le constructeur commun et afficher le diagnostic d’absence dans la Fabrique.
- [x] 2. Vérifier les deux noms isolés, leur coexistence et les refus sur les parcours Fabrique et CI/CD, dont l’arbre Git figé.
- [x] 3. Vérifier la cohérence OpenSpec et les supports documentaires.

Preuve CAB `STAGE-1099-8-dockerfile-selection` : trois tests réussis, avec six cas par parcours et vérification de `--file`. La CI/CD lit des instantanés Git de dépôts temporaires. Docker et le stockage des reçus sont isolés par des doubles de test.
