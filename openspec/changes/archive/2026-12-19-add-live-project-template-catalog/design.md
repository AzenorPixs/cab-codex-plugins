# Conception

Les lignes de catalogue sont calculées sur les octets du système de fichiers. Le projet conserve les empreintes des fichiers, le dernier SHA-256 de DEVOPS.md écrit par CAB et les références aux sources. Une projection Electric par projet ne contient que les métadonnées visibles. La migration est additive et réversible sans supprimer de document.

Un observateur du service raccorde les événements du système de fichiers au recalcul du seul projet touché. Le changement de référence générique est diffusé à tous les projets. La réconciliation couvre le redémarrage, la perte d’événements et les projets temporairement indisponibles.

Les écritures de fichiers appartiennent au compte du projet. Les squelettes utilisent une création exclusive. Une divergence dans AGENTS.md ou dans le bloc géré de DEVOPS.md est sauvegardée avant synchronisation. Les sections libres de DEVOPS.md restent en place lors d’une régénération du bloc. Un fichier externe intégral est sauvegardé avant publication de la version CAB. Les empreintes identiques évitent les réécritures et boucles. Une révision concurrente entraîne une nouvelle lecture.
