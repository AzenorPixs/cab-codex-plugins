# Conception

La page d’accueil affiche les huit fiches dans l’ordre du menu. Elle reprend la présentation des révisions de Prompts, les compteurs et icônes de Mandats, et l’horodatage de Sessions. La largeur de Nom est celle du nom le plus long avec les marges du tableau. Le conteneur peut défiler horizontalement sur écran étroit.

Les administrateurs ouvrent depuis le tableau un overview de métadonnées ou un overview du document intégral. La version est la seule métadonnée modifiable. L’enregistrement l’inscrit dans le document, sous forme de commentaire pour .gitignore. La version historique est conservée à la lecture. Les deux overviews utilisent le contrôle de révision existant et conservent le brouillon en cas de conflit. L’édition du document intégral préserve les variables de publication de CODING_RULES.md.

`project_templates` conserve les données du catalogue. L’API fournit l’état initial et Electric actualise les lignes auprès des utilisateurs authentifiés à partir d’une table PostgreSQL dédiée, limitée aux champs affichables. Cette projection reconstruisible est alimentée dans la même transaction que les données du catalogue et exclut le contenu et les variables de publication. Les métadonnées sont dérivées du document courant et réconciliées après un échec partiel d’enregistrement.

La migration TED déclare la projection comme reconstruisible ainsi que les colonnes dérivées ajoutées à la table métier. Le retour après recette retire ces objets et préserve les documents d’origine, les personnalisations et les variables de publication.
