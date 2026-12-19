# Tâches

- [x] Reprendre le changelog attesté et calculer un passage compatible avec l’inventaire réel.
- [x] Admettre la preuve du bail expiré lors d’un retour nécessaire et qualifier les refus.
- [x] Vérifier le traitement borné du code 40P01 avant effet.
- [x] Qualifier le scénario 544 et une publication change en atelier CAB.

## Preuves

- CAB 3030 valide le canon publication-cycle. Le delta a passé la validation stricte.
- CAB 3031 exécute six tests. La reproduction de la décision du reçu 544 utilise des instantanés instrumentés. Les variantes périmètre projet et change vérifient les retours légitimes et les protections d’écriture ou d’effet divergent.
- Deux transactions PostgreSQL concurrentes provoquent un véritable interblocage en atelier. Une seule transaction est retentée et les deux écritures finales sont confirmées. La borne et le refus des autres erreurs SQL sont testés.
