# Conception

## Projection des compteurs

La projection d’une action indique que ses compteurs sont à recalculer lors de la création ou d’une révision Markdown. Le traitement périodique du catalogue calcule les deux valeurs et les publie ensemble dans PostgreSQL. La migration marque les entrées existantes à recalculer. La lecture de liste sélectionne les valeurs persistées. Electric propage leur changement avec la projection existante.

Le nombre de mots suit le comptage Unicode de la fiche. Le nombre estimé de tokens est la taille UTF-8 divisée par quatre et arrondie au supérieur. Le retour de migration retire les champs dérivés.

## Édition du document

Le bouton placé avant les onglets ouvre un éditeur de la taille disponible, avec commandes en bas et défilement dans le document. L’enregistrement réutilise la confirmation de version et le contrôle de révision. La fermeture ou l’annulation abandonne le brouillon de cette ouverture. Une fiche de la corbeille demeure consultable en lecture seule.
