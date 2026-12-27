## État et responsabilité

Le catalogue APT conserve l’identité de chaque variante et le nom réel du paquet. Pour PostgreSQL 17, Debian et PGDG partagent la présence dpkg, les chemins de données et la version locale. L’origine du paquet constatée reste distincte du choix d’une source pour une installation future. Debian est le choix initial lorsque le serveur 17 est absent. Le suivi des versions utilise les index de la provenance choisie et les paquets liés.

Les métadonnées et reçus reprennent la sérialisation des opérations du catalogue. Les entrées historiques sans identité de variante suivent leur contrat existant. L’évolution est additive au format de données existant.

## Plan et transaction

Un dépôt inactif peut être activé après confirmation. Toute installation actualise les index signés avant la mutation et revalide le plan. Si le départ, les candidats ou les effets changent, l’Overview doit présenter un nouveau plan. La provenance et la version Debian complètes sont vérifiées avant un remplacement. Le plan annonce les clusters à redémarrer et distingue le retour de version.

Le retrait utilise remove et conserve la configuration, les données et les paquets nécessaires ou partagés. Une tentative interrompue garde son reçu et sa protection en l’absence de preuve de toutes ses postconditions. Les tests de mutation utilisent un banc jetable.
