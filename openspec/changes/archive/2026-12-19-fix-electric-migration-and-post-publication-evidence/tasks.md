# Tâches

- [x] Qualifier la migration avec des rôles distincts et une reprise idempotente.
- [x] Permettre la comparaison de contenu lisible et la requalification en clôture.
- [x] Qualifier la conservation de la livraison d’origine et documenter les preuves.

## Revue factuelle

- CAB 3074. Sur PostgreSQL 17, le rôle de migration applique le schéma et l’installateur inscrit deux fois la projection sans doublon ni perte de données.
- CAB 3075 et 3076. Six tests ciblés et sept tests de non-régression DEVOPS passent.
- CAB 3077. Le canon publication-cycle est valide. Le delta OpenSpec strict couvre le cycle de publication et la plateforme.
- La lecture seule du RUN d’origine confirme l’admissibilité du contrôle TypeScript et les entrées du reçu 547. La reprise réelle suit l’activation du correctif.
- README.md, BUILD.md, TECHNICAL.md et la cartographie décrivent les responsabilités modifiées. Les prescriptions générales et l’inventaire d’environnement du projet restent applicables.
