# Conception

Le générateur retire le titre hérité à l’insertion. La réconciliation détecte ce titre uniquement dans un bloc CAB validé, sauvegarde le relevé précédent et conserve les notes hors bloc.

Le catalogue et sa fiche utilisent la même lecture bornée. DEVELOPMENT_MAP.md et TECHNICAL.md disposent de 2 Mio dans un projet. Les plafonds d’écriture et de lecture des autres documents restent ceux des parcours existants. La lecture ouvre un fichier régulier sous la racine du projet sans suivre de lien.
