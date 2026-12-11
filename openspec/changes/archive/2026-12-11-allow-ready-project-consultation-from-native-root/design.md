# Conception

DOP sélectionne le projet par sa racine canonique enregistrée. `project_read` accepte l’identifiant technique ou l’identifiant du projet. Les points d’entrée transmettent au contrôle commun l’identité CAB authentifiée, le projet demandé et le SID issu du CLI Codex ou du contexte natif MCP. Le service vérifie le journal natif du compte et, pour MCP, la provenance du connecteur. La racine enregistrée dans le journal doit être exactement celle du projet. Un worktree reste admissible pour les parcours qui le prévoyaient.

Les deux opérations sont en lecture seule. Les associations Web–Codex et les attributions existantes continuent de servir les parcours qui les utilisent. Les autorisations de RUN, de modification ou de livraison restent indépendantes. Le correctif ne change pas le schéma et ne requiert aucun rattrapage des projets historiques.
