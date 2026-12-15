# Finalisation autonome des sessions CAB

## Why

Une clôture peut avoir un reçu valide et laisser un index local ouvert. Le déplacement des écritures et le rapprochement des modes Git et POSIX peuvent empêcher à tort la restitution. Une session peut rester visible comme incomplète après la fin native.

## What Changes

Rapprocher les chemins d’archive aussi en clôture locale, vérifier les modes selon la configuration Git effective et poursuivre la restitution sous contrôle du service. L’archivage suit les autorisations du RUN. Exposer l’attente et les divergences au client et au protocole du LLM.

Les preuves des archives de réconciliation d’index, de reprise native, d’archivage et de report de worktree sont conservées. Le RUN de l’historique Git sert de reproduction.
