# Tâches

- [x] 1. Corriger l’enregistrement du chemin normal de réconciliation.
- [x] 2. Admettre puis enregistrer la reprise d’une réconciliation ouverte sur preuve Git complète.
- [x] 3. Qualifier la preuve de succès, le refus d’un écart et l’idempotence.

## Vérifications

La recette locale a exécuté quatre scénarios Git en atelier. Deux aperçus
successifs donnent la même preuve et laissent les octets de l’index privé
intacts. Une édition locale, une référence divergente et une sauvegarde
modifiée entraînent un refus.
