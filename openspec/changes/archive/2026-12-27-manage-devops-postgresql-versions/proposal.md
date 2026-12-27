## Pourquoi

La rubrique Base de Données doit présenter et gérer les versions PostgreSQL installables sur Debian 13. Debian et PGDG distribuent tous deux le paquet `postgresql-17` et utilisent les mêmes clusters sur l’hôte.

## Périmètre

- Présenter un bloc par majeure, avec un bloc 17 unique et un sélecteur Debian/PGDG.
- Ajouter les variantes au catalogue APT avec leur dépôt et leur client `psql` versionné.
- Confirmer l’installation, la mise à jour, le changement de provenance et le retrait en réutilisant les plans et reçus APT.
- Afficher les données locales et protéger les clusters lors du retrait.

Le delta complète `system-platform`. Les archives du catalogue APT, des mises à jour, des reçus interrompus et des dépôts par version Debian sont conservées.
