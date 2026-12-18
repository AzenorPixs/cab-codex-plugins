# Conception

Le catalogue réconcilie les fichiers modèles admissibles de la racine distribuée et le relevé DEVOPS de l’état privé CAB. PostgreSQL conserve les révisions et Electric diffuse les métadonnées. Le lecteur de la fiche utilise le même inventaire. Les versions existantes sont conservées et les squelettes conservent une déclaration vide. Les sauvegardes CAB d'une copie de projet utilisent la version courante du projet.

CAB fournit un seul générateur de document version 0.8, appelé par le planificateur et par la commande authentifiée du portail. Il reprend les sondes DIU d’hôte, les chemins d’exécutables et les inventaires passifs Python et JavaScript. Le modèle générique décrit l’hôte et signale les rubriques sans contexte projet. Les valeurs d’Administration → Projets fixent les chemins et l’identité POSIX. Le serveur PostgreSQL est sondé via la connexion applicative existante.

Le planificateur conserve une échéance quotidienne aléatoire et déclenche un rattrapage si nécessaire. L’écriture du document est atomique. Un échec conserve la dernière copie exploitable. Le SHA-256 est dérivé des octets servis et la projection est réconciliable après interruption. La copie vers le projet est une création atomique sous son identité et préserve tout fichier existant. Le modèle généré remplace le DEVOPS.md statique dans la distribution fonctionnelle.
