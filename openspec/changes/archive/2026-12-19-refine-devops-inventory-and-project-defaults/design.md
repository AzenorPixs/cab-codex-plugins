# Conception

Le service conserve une observation volatile de son environnement dans son répertoire runtime avant le démarrage de l’API. Le fichier modèle dans l’état privé de CAB reste la référence du contenu générique. Sa lecture atomique fournit ensemble les octets et le SHA-256 utilisé pour un relevé de projet.

La génération dans un projet ajoute son inventaire borné. Le bloc géré par CAB contient un marqueur avec le SHA-256 du modèle et une empreinte de son propre contenu. Une régénération explicite vérifie la révision du fichier et protège une modification du bloc. Un fichier historique sans marqueur est conservé et peut être enrichi par un bloc géré distinct.

Les paramètres d’administration sont stockés sous la protection de la configuration CAB. La projection publique ne contient aucun secret. CAB ajoute les valeurs manquantes sous l’identité du projet et compare la révision locale avant toute écriture. Les sondes LXC et Docker sont bornées et distinctes.
