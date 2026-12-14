# Tâches

- [x] 1. Séparer le prévol de la cible et l’admission du plan déclaré pour une opération TED, en conservant les adaptateurs historiques.
- [x] 2. Attester et appliquer les effets PostgreSQL, Electric et runtime sur la cible active, puis vérifier leur inverse borné.
- [x] 3. Qualifier deux migrations successives sur une même cible et les refus, reprises et restaurations.
- [x] 4. Vérifier la cohérence OpenSpec et les documents touchés, et préparer l’archivage du change.

## Preuves avant archivage

- 1–3. Recette CAB 2536, code de retour 0. Deux migrations successives sur PostgreSQL, lecture du lot via une instance Electric de recette, refus de plan divergent, protection des valeurs écrites et reprise du reçu avant la restauration.
- 3. Recette historique CAB 2540, cinq tests réussis, dont la continuité du contrôleur et le témoin Web existant.
- 4. OpenSpec strict, reçu CAB 2537, code de retour 0. Revue des documents de déploiement et du cadrage technique.
