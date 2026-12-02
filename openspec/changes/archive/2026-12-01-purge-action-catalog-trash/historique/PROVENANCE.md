# Provenance des archives reprises

Les documents dans les deux dossiers historiques sont les copies intégrales
des archives d’origine. Les deltas conservés documentent leur état lors de
la livraison. Les exigences applicables figurent dans le canon OpenSpec et
les deltas du change de remplacement.

| Archive d’origine | RUN et reçu de clôture | Preuves sélectionnées par CAB |
| --- | --- | --- |
| `openspec/changes/archive/2026-11-30-manage-action-catalog-lifecycle` | `CAB-ACTIONS-LIFECYCLE-20261130` · `POLICY-FINALIZE-978` | `1430` lifecycle-db · `1429` lifecycle-web · `1431` package |
| `openspec/changes/archive/2026-11-30-integrate-prompt-dispatch-cab` | `SCM-INTEGRATE-PROMPT-CAB-20261130` · `POLICY-FINALIZE-986` | `1480` prompt-resolver · `1482` prompt-package · `1481` openspec-strict · `1483` project-publication |

- [Rapport SGS du cycle de vie](2026-11-30-manage-action-catalog-lifecycle/STATISTICS.md) · SHA-256 `ebb5ade154e553cd308511f3a82030ffe3a3ba1fdde2b86e6aaac5ce6bb9c78e`.
- [Rapport SGS de la distribution PROMPT](2026-11-30-integrate-prompt-dispatch-cab/STATISTICS.md) · SHA-256 `3cd9c74a03186cd11b77def18b6fc2e78ce7ba00e27a67181346342a02fce2ae`.

Le contrôle `1429` atteste TypeScript et Vite. La preuve `1480` relève du
contrat de résolution alors applicable, qui traitait TED. Le remplacement
limite le retrait de TED aux sources du corpus CAB déjà concernées. Les
résultats historiques conservent leur révision et leur portée d’origine.
