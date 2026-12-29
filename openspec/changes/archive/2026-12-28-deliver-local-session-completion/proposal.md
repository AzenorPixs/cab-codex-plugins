## Motivation

Publier sous CICD le correctif CCAB déjà qualifié et activé localement sur HVP1.
Le change `reconcile-local-session-completion` et le reçu `POLICY-FINALIZE-1281`
portent la conception, les essais d’origine et leur historique.

## Périmètre

Reprendre uniquement les sources, les deltas canoniques et les tests de ce
correctif dans un worktree CAB. Qualifier la version candidate et vérifier
le paquet Debian officiel avant son installation sur HVP1 par CABU.
