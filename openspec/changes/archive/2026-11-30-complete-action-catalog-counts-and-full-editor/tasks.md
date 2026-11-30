## 1. Compteurs du catalogue

- [x] 1.1 Persister les compteurs, initialiser les entrées existantes et recalculer en arrière-plan après création ou modification.
- [x] 1.2 Afficher les deux colonnes et actualiser les listes via Electric.

## 2. Fiches du catalogue

- [x] 2.1 Ajuster le titre et la ligne des métadonnées.
- [x] 2.2 Ouvrir et éditer le Markdown intégral, avec défilement, enregistrement et annulation.

## 3. Vérification

- [x] 3.1 Qualifier PostgreSQL, la propagation Electric et les deux fiches dans Chromium et Firefox.
- [x] 3.2 Vérifier la cohérence des spécifications et de la documentation.

## Sous-lots normalisés

Repère provisoire `complete-action-catalog-counts-and-full-editor`, code non
attribué. Les identifiants définitifs seront établis après attribution par ACL.

| Unité | Tâches | Dépendance et critère | Preuve du 30 novembre 2026 |
| --- | --- | --- | --- |
| Compteurs du catalogue | 1.1, 1.2 | La projection conserve les deux valeurs et Electric les diffuse après écriture. | PostgreSQL isolé, flux WAL Electric et actualisation du tableau ouvert dans les deux navigateurs. |
| Fiches du catalogue | 2.1, 2.2 | L’éditeur intégral dépend des contrôles de révision et version existants. | Chromium et Firefox, titre et ligne dédiée, contenu défilant, enregistrement et annulation. |
| Vérification | 3.1, 3.2 | Migration et interface réalisées, documentation synchronisée. | Migration aller-retour, TypeScript, Vite et OpenSpec. RUN `SCM-ACTION-CATALOG-20261130`. |
