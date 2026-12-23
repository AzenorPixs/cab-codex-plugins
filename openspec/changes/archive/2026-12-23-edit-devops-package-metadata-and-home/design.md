## Navigation

Le menu horizontal partagé utilise l’accueil Paquets comme destination de Maison. Les autres rubriques DevOps continuent d’utiliser leur accueil actuel.

## Édition

La fiche initialise un brouillon depuis la ligne sélectionnée. L’administrateur peut annuler ou enregistrer. L’enregistrement réussit avant la fermeture de la fiche et le rechargement du catalogue. Un refus est affiché dans la fiche avec le brouillon.

L’API maintient les identifiants dans le chemin et vérifie la révision des métadonnées sous verrou PostgreSQL. Les relevés asynchrones ne changent pas cette révision. Les écritures vérifient les opérations protégées. Les validations de provenance APT et de release GitHub reprennent les règles des ajouts. Flatpak conserve la référence Flathub et permet de modifier le libellé.

Le stockage réutilise les documents JSON des catalogues. Les reçus existants et l’état local demeurent disponibles. Les relevés dépendant d’un choix de source modifié sont requalifiés. Aucun changement de schéma n’est requis.
