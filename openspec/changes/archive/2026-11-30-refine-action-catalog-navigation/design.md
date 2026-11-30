# Conception

La colonne de gauche reprend le titre et le bouton d’ajout de Projets. Le menu Accueil, Mandats, Prompts est rendu dans le corps. Les routes des listes et fiches restent anglaises. La création réutilise l’API Markdown et ouvre la fiche du document créé.

La projection existante dans la table actions reçoit une colonne version. La liste lit PostgreSQL. Electric transmet les métadonnées du catalogue sans le contenu Markdown. Le service recalcule la version lors d’une édition ou d’une resynchronisation. La migration peuple les lignes existantes à partir du Markdown déjà projeté.
