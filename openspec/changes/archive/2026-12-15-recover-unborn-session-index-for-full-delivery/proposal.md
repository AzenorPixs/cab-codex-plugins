## Pourquoi

Un RUN peut ouvrir son index privé avant le premier commit du dépôt. Si CAB crée ensuite ce commit sans rattacher l’index à une base, le plan du changelog peut fonctionner alors que le prévol de publication CICDF refuse le RUN.

## Périmètre

- Rattacher à une base attestée les nouveaux RUN qui traversent la création du premier commit par CAB.
- Prévoir un aperçu administratif en lecture seule et une application avec empreinte et reçu durable pour les index déjà ouverts sans base.
- Admettre une nouvelle tentative de Publication du même RUN si le candidat, les références et les preuves concordent.

## Impact

Les deltas complètent `git-delivery-recovery` et `publication-cycle`. Le parcours s’applique à tout dépôt admissible. Synscope fournit les conditions de la recette historique.
