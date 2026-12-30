## Why

Une base créée dans DevOps conserve postgres comme propriétaire. Le cluster hébergeant CAB contient aussi des bases ordinaires dont l’inventaire DevOps et la propriété doivent être administrables depuis leur fiche.

## What Changes

- Confier la propriété de chaque nouvelle base à son rôle dédié et afficher les droits du propriétaire à la création.
- Permettre le changement de propriétaire et l’activation ou la désactivation du drapeau DevOps dans Éditer sur une base ordinaire, y compris sur l’instance qui héberge CAB.
- Actualiser le tableau après confirmation et réutiliser la cascade du modèle DEVOPS.md vers les relevés des projets lorsque l’inventaire change.

- Autoriser la suppression confirmée des bases ordinaires et expliquer les refus. Ajouter un drapeau Protégé dans Ajouter et Éditer.

## Impact

La fiche PostgreSQL, son API et ses contrôles de recette évoluent. La base applicative CAB, la base postgres et les modèles sont exclus des nouvelles mutations et suppressions. Les archives antérieures gardent leurs scénarios et preuves propres.
