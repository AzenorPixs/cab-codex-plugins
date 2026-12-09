# Aligner la version déclarée à Publication

## Why

Une livraison CAB peut produire un tag et un paquet à jour tandis que la version déclarée du projet demeure ancienne. L’écart impose une correction manuelle répétée.

## What Changes

Réserver `project.env` à l’étape 11 pour les livraisons versionnées. Le moteur aligne uniquement `PROJECT_VERSION` après validation du commit local et avant les envois. Il vérifie la projection et conserve les règles NV et les limites des mandats Git seuls.
