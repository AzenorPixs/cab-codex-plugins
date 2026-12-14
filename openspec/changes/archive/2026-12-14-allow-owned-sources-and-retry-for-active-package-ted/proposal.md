# Utiliser les droits du propriétaire pour le paquet actif TED

## Why

Le prévol et le report du paquet actif TED vérifient un fichier source sous l'identité du codeur même lorsque le propriétaire du projet peut réaliser l'opération et que le codeur possède déjà les droits nécessaires. Un refus de cette forme rend ensuite le même prévol indisponible.

## What Changes

Réutiliser le parcours d'accès du propriétaire autorisé au prévol et au report du paquet actif. Permettre un nouveau prévol du même RUN après correction d'un refus de droits, sous la même autorisation de fichiers et d'empreintes et avec les gardes d'effets existantes.

L'archive `preserve-ted-web-build-input-access` conserve le contrat distinct de copie des entrées Web. Les archives `enforce-ted-live-host-first` et `reconcile-reported-ted-deployments-with-package-manifests` conservent leurs preuves, l'autorisation du paquet actif et le contrôle de son manifeste.
