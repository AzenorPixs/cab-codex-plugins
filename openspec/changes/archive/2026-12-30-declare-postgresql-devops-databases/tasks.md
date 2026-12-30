## Réalisation

- [x] 1.1 Enrichir l’inventaire et grouper la section Serveur par instance.
- [x] 1.2 Conditionner les rubriques et les variables PostgreSQL du projet à PROJECT_DB.
- [x] 1.3 Ajouter le bloc PostgreSQL de tests et ses accès, en conservant les anciennes clés.
- [x] 1.4 Mettre à jour la documentation concernée.

## Qualification

- [x] 2.1 Valider OpenSpec, la génération, le provisionnement et la protection des secrets.
- [x] 2.2 Vérifier le service actif avec TED et reporter les sources qualifiées.


## Preuves de qualification

- Les 27 tests et la validation OpenSpec stricte sur la cible active sont attestés par les reçus CAB 3946 et 3947. Les contrôles après report sont attestés par 3948 et 3949.
- TED a vérifié puis reporté la révision 9a9570934f44feb6d44761f84730e7e629ba260fbb60da6cc2bf8a959ae876bf, avec schéma PostgreSQL conservé.
- Le diagnostic local du projet CAB confirme un en-tête unique « PostgreSQL de tests », la séparation avec la section précédente, les cinq clés sous l’en-tête et une connexion réussie à la base devops avec l’accès généré.
- Les tests couvrent les destinations héritées différentes, la conservation de leurs affectations, les conflits de destination, le contrôle OID et nom pour l’accès enregistré, le regroupement des clés et les projets avec ou sans PostgreSQL.
- README.md, TECHNICAL.md et la cartographie décrivent le modèle général et son adaptation. Le relevé DEVOPS.md reste produit par CAB. Les contrats de construction et les dépendances ne changent pas.
