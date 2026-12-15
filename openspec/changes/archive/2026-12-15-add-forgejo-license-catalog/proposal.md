# Catalogue des licences Forgejo

## Objectif

Présenter les licences standard de Forgejo dans la fiche Licences de l’espace Modèles. Chaque licence devient un fichier Markdown versionné et un bouton qui ouvre son texte intégral dans un overview.

## Périmètre

Importer le catalogue standard Forgejo 16.0.2 depuis la révision `d7471ea487788c5d6f711a61436a45bf47601948` et distribuer les fichiers dans le paquet CAB. Servir le catalogue et les textes au portail authentifié. La route `/templates/licenses` remplace `/templates/license` et reçoit les liens de l’espace Modèles. Elle reprend la taille de titre du registre des incidents. Les boutons suivent l’ordre alphabétique et passent à la ligne selon la largeur disponible.

## Provenance OpenSpec

Le delta complète `system-platform`. Les archives `add-template-navigation`, `distribute-project-templates` et `add-project-template-catalog` restent les références de la navigation, de la distribution et de l’accueil Modèles. L’archive `factorize-incident-register-layout-and-links` fournit la référence de présentation du titre.
