## Why

Une livraison versionnée peut avoir enregistré le commit et le tag puis rester en état UNKNOWN lorsque la projection protège des fichiers locaux déjà intégrés au commit. Le reçu historique 519 illustre ce blocage.

## What Changes

CAB vérifie les préimages locales, conserve une sauvegarde durable et reprend la projection et la publication sur le reçu d’origine lorsque les preuves concordent. Les divergences et effets aval incertains restent protégés.

## Impact

Le parcours post-commit existant est étendu. Les forges, le contrat de versionnement et les reçus historiques conservent leurs effets attestés.
