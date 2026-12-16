## MODIFIED Requirements

### Requirement: Catalogue des licences Forgejo
CAB MUST fournir un fichier Markdown versionné par licence dans `integrations/templates/licences/` et le distribuer dans le paquet. Le catalogue et les textes MUST être accessibles via l’API authentifiée. La projection reconstruisible `licence` MUST stocker une ligne par identifiant avec une catégorie, les métadonnées attestées et les compteurs du Markdown.

#### Scenario: Affichage de la liste des licences
- **WHEN** l’utilisateur ouvre la fiche Licences ou une sous-page
- **THEN** le menu horizontal propose une icône d’accueil suivie des liens Conditions, Contenus, Copyleft, Domaine Public, Données, Matériel, Permissives et Polices vers leurs sous-pages
- **AND** l’icône d’accueil renvoie à `/templates/licenses`, qui affiche le tableau complet, y compris les licences à classer
- **AND** le tableau reprend la typographie des Sessions et affiche Nom, Version, Année, Mot, Token et Site
- **AND** la catégorie sélectionnée filtre les lignes depuis les catégories stockées sans colonne visible supplémentaire
- **AND** le champ Rechercher au niveau du titre filtre les noms de la sous-page et la liste est triée par nom puis paginée

#### Scenario: Consultation d’une licence
- **WHEN** l’utilisateur active le nom d’une licence au clavier ou à la souris
- **THEN** un overview charge et affiche le Markdown intégral en lecture seule
- **AND** la fermeture restitue le focus au nom sélectionné
- **AND** la colonne Site ouvre le site officiel, à défaut un article Wikipédia vérifié ou la fiche d’un référentiel de licences reconnu
- **AND** une donnée non attestée s’affiche par un tiret et le nombre de tokens est indiqué comme une estimation

#### Scenario: Reconstruire la projection de licences
- **WHEN** CAB initialise ou resynchronise le catalogue fourni
- **THEN** la table `licence` reflète les fichiers et métadonnées de la version courante sans doublon
- **AND** une lecture concurrente ne reçoit pas un lot partiellement synchronisé
