## Motivation

CAB prépare déjà plusieurs candidats TED privés pour un même portail. Chaque RUN attend ensuite de pouvoir réserver toute la cible pour sa bascule, ses contrôles et son report. Des contributions Web indépendantes doivent pouvoir être qualifiées en parallèle sur une génération commune.

## Périmètre

- Admettre sur une même cible Web des contributions explicitement consenties par les RUNs concernés.
- Construire et vérifier une génération composée, effectuer une seule bascule et attester chaque recette dans son RUN d’origine.
- Recomposer après le rejet d’une contribution et réconcilier toute bascule à résultat indéterminé.
- Utiliser le même runtime et le même schéma de base de données pendant la recette TED.

## Références et impact

Les archives `enable-concurrent-ted-candidates`, `requalify-concurrent-ted-candidate-on-changed-base` et `enable-ted-active-web-deployments` restent les références pour les candidats privés, les préimages et la bascule atomique. Le delta étend leur contrat pour une génération qui inclut plusieurs RUNs. Le parcours individuel reste disponible, avec ses reçus et ses réservations.

## Reprise après un refus d’atelier ou de préparation Git

La reprise conserve le RUN, le worktree et les reçus autorisés. CAB contrôle les racines d’outils à l’admission et permet de corriger un alias non canonique lorsque les essais concernés ont été refusés avant tout dispatch. Un index PENDING lié à un worktree existant doit pouvoir être transféré avec ce worktree vers un RUN de reprise déjà admis.
