# Aligner l’observation de l’état sur la consultation native

## Pourquoi

Sur CAB 4.16.5, depuis le chat Codex de `popenidm`, DOP est prêt et
`project.read` retourne le projet. L’observation de son état échoue avec
`project-not-authorized` par MCP et CLI avant la lecture de `PROJECT_STATE`.
La révision 4.16.3 contient les mêmes chemins d’autorisation.

## Périmètre

Étendre le contrôle de `project.read` à `project.state.observe`. Le SID
du CLI provient du contexte du chat et le MCP conserve sa preuve de
connecteur. Préserver la réponse, l’identifiant interne et `include_lower`.
L’opération reste une lecture. Les contrôles d’initialisation, de transition,
de RUN, de modification et de publication restent applicables.

## Sources et validation

L’archive `allow-ready-project-consultation-from-native-root` fournit les
critères de racine exacte, d’absence de grant et d’isolement des écritures.
Les archives `reevaluate-and-transition-project-state`,
`derive-monotonic-project-state`, `consolidate-project-state-overview-counters`
et `initialize-project-state-from-evidence` restent les références
historiques des réponses, des preuves et des mutations. Toutes sont
conservées avec leurs tâches et leurs reçus. Le delta étend le canon
`prompt-dispatch-cab` et les tests requalifient les critères concernés.
Aucune migration de données.
