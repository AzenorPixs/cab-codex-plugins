## Motivation

Les réglages d’Administration → Projets doivent se répercuter sur les pages ouvertes après une modification locale ou un enregistrement dans CAB.

## Modification

- Ajouter « Chemin absolu des outils de développements » en première position.
- Définir les valeurs par défaut `/root`, `/root/projects`, `root` et `root`.
- Projeter les valeurs du JSON dans PostgreSQL et diffuser les changements aux administrateurs via Electric.

## Impact

La capacité `system-platform` évolue avec une migration PostgreSQL additive. Les réglages existants et le catalogue de projets sont conservés.
