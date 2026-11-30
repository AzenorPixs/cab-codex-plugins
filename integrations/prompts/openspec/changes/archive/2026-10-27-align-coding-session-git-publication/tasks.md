## 1. Règles communes

- [x] 1.1 Formaliser dans `TECHNICAL.md` le commit global non ignoré et la
  publication séquentielle du même SHA avec résolution divergente protégée.
- [x] 1.2 Mettre à jour `INDEX.md` et `CHANGELOG.md` pour refléter ces règles et
  l'incrément de version.

## 2. Prompts de codage

- [x] 2.1 Aligner SCM, ISM et CISM.
- [x] 2.2 Aligner SCMP, ISMP, CISMP et ACSP.
- [x] 2.3 Porter chaque prompt à 0.2 et vérifier qu'aucune
  commande ou dépendance de synchronisation externe ne figure dans les prompts.

## 3. Validation

- [x] 3.1 Vérifier l'ordre local, Forgejo, GitHub, GitLab et la cohérence des
  règles de commit et de lease dans les sept prompts.
- [x] 3.2 Valider le change OpenSpec et vérifier le diff pour les espaces,
  l'encodage, les fins de ligne et les fichiers hors périmètre.
