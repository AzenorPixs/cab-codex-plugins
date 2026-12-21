# Disposition des onglets

Utiliser le retour à la ligne Flexbox dans les barres partagées. Le lecteur de documents hérite de cette disposition et garde des onglets de largeur homogène, limités à la largeur du panneau. La navigation de projet se replie aussi quand son panneau est étroit sur un écran large.

La sélection, l’ordre et la hiérarchie sont gérés par les composants existants. Les rangées supplémentaires augmentent la hauteur du lecteur et le contenu du document garde son espace de défilement.

La recette démarre sur la fiche `.gitignore` du portail actif, puis couvre les lecteurs apparentés et les barres de tableaux et de navigation. Elle observe le nombre de rangées, l’absence de défilement horizontal de la barre et la sélection au clavier et à la souris. TED conserve la génération précédente pour une restauration en cas d’échec.
