## Inventaire et effets

CAB croise les branches locales, les rattachements de Git et les worktrees
inscrits au registre, à partir de la branche principale configurée. L’identité
comprend le chemin, la révision, le rattachement et les propriétaires CAB.
Les changes ouverts, les sessions actives ou en pause et leurs ressources
restent protégés. Les états indéterminés demandent une réconciliation.

Le moteur réutilise le reçu de livraison lié au RUN quand sa révision est
intégrée. Il applique les contrôles existants de contenu et de préimages avant
retrait. Une décision identifie l’intégration, la mise à l’abri du contenu ou
le rapprochement d’identité à effectuer. Le reçu permet de reprendre après
ces actions et le moteur relit toutes les preuves avant tout retrait.

Le bilan final distingue les protections légitimes des décisions et des
incertitudes restantes. Une reprise poursuit le même reçu. Elle ne rejoue
pas une opération dont l’effet reste indéterminé.
