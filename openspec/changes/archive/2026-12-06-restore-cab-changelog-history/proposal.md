# Restaurer l’historique du changelog CAB

## Why

Le journal CAB contient des versions recopiées dans des puces. L’Action Changelog les refuse et demande la reconstitution de leurs rubriques.

## What Changes

- Restaurer les rubriques et les descriptions à partir des tags, commits, reçus de livraison et archives OpenSpec.
- Utiliser l’identifiant OpenSpec établi, ou la référence du commit qui contient l’entrée lorsque l’identifiant OpenSpec manque.
- Écarter les trois versions dont la minute reste sans preuve, 0.73.0, 0.74.0 et 0.85.1. Le tag 3.89.0 conserve leur contenu original.
- Valider le fichier à l’étape 11 et livrer la refonte par CICDF puis CABU.

L’original est le blob CHANGELOG.md du tag 3.89.0, d’empreinte SHA-256 `5ee64b60a3ca9f7c9769d293f32be500d212ea91e92f4183a2fe4613b7bb4a22`. Le catalogue introduit en 3.59.0 est rattaché à `add-action-catalog` et à la livraison 323.
