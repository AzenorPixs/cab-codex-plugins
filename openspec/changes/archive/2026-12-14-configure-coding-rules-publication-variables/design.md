## Affichage

Le panneau Markdown de CODING_RULES.md occupe la moitié de la hauteur utile actuelle avec un minimum lisible. Le champ de publication est associé à la famille de langage active par une clé stable. Le document complet reste accessible par le bouton Ouvrir CODING_RULES.md.

## Stockage et révision

Une table PostgreSQL de modèles porte la ligne CODING_RULES.md. En l’absence de ligne, CAB lit la personnalisation historique locale ou le modèle livré, et expose les listes initiales. Le premier enregistrement matérialise la ligne avec les deux valeurs dans la même transaction. Une révision couvre le document et les listes. La copie historique est disponible pour le repli et les autres modèles continuent à utiliser le stockage local.

La migration de schéma est additive. La restauration TED vérifie l’absence de données à perdre dans la table ajoutée. La recette est réalisée sur des données de test contrôlées et la suppression d’une donnée métier n’entre pas dans le retour arrière automatique.

## Provenance

- Édition des modèles distribués (`openspec/changes/archive/2026-12-06-edit-distributed-project-templates/tasks.md`) : sauvegarde, droits, conflit et édition intégrale. Le périmètre des quatre modèles et ses preuves historiques restent dans l’archive.
- Titres des sections (`openspec/changes/archive/2026-12-03-show-template-section-headings/tasks.md`) : titre source, hiérarchie et régression de l’éditeur Actions. Les autres modèles, le cas gitignore et les preuves historiques restent dans l’archive.
- Navigation (`openspec/changes/archive/2026-12-03-add-template-navigation/tasks.md`) et distribution (`openspec/changes/archive/2026-12-03-distribute-project-templates/tasks.md`) : preuves de référence pour l’accès direct à la fiche et le chargement du modèle initial.
