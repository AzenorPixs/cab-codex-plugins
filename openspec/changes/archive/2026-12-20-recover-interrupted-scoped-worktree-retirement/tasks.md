# Tâches

- [x] Borner la reprise du nettoyage après un deadlock PostgreSQL.
- [x] Rapprocher sur preuves le retrait déjà effectué et reprendre le même reçu.
- [x] Qualifier les variantes Git et les protections et valider OpenSpec.

## Vérifications

- `STAGE-1232-8-worktree-retirement-tests` : sept cas réussis, dont Git NV, variante versionnée, références manquantes ou divergentes et reprise bornée.
- `STAGE-1232-8-worktree-retirement-spec` : delta OpenSpec strict valide.
- `ccab-resume-worktree-postcommit-555` : reprise de 555 admise sur le commit acquis, sans rejeu et sans tag.
