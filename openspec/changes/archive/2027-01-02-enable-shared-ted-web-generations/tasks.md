## 1. Composition et recette Web

- [x] 1.1 Admettre les RUNs consentants, construire la génération composite et vérifier les préimages et les dépendances.
- [x] 1.2 Activer une seule génération et attester les contrôles et les reports par RUN.
- [x] 1.3 Retirer une contribution rejetée, restaurer le portail si nécessaire et réconcilier les effets interrompus.

## 2. Validation et livraison

- [x] 2.1 Valider le delta OpenSpec en mode strict et qualifier la concurrence, le conflit, le retrait et la reprise.
- [x] 2.2 Vérifier le fonctionnement du profil individuel et l’intégrité du runtime et du schéma pendant la recette.
- [x] 2.3 Qualifier le scénario à deux RUNs sur un portail de recette avant l’archivage.

La publication CICD, l’activation CABU et la répétition de la recette sur le portail installé suivent leurs reçus après l’archivage.

## 3. Correction du moteur de reprise

- [x] 3.1 Vérifier et transférer ensemble un worktree existant et son index PENDING, sans recréer de copie ni de RUN.
- [x] 3.2 Valider les racines d’atelier à l’admission et corriger un alias déjà déclaré dans le même RUN sur preuves sans dispatch.
- [x] 3.3 Qualifier les refus en cas de divergence d’identité, de sources, de demande concurrente ou d’effet non réconcilié.

## Preuves

- Recettes moteur en atelier, dont l’observation concurrente de la génération par HTTP, le conflit de chemins et la reprise après réponse perdue : reçu CAB 4081, 27 contrôles.
- Validation OpenSpec stricte : reçu CAB 4082.
- Préparation réelle du RUN de reprise : index PENDING et inode d’origine conservés, avec 28 écritures du RUN précédent vérifiées avant transfert.
