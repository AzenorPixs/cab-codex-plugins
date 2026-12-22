## Réalisation

- [x] 1. Vérifier la chaîne des reports et les reçus de fusion avant de réintégrer les fichiers.
- [x] 2. Tester la reprise de bases antérieures, les fusions et les refus sur divergence.
- [x] 3. Valider et synchroniser le delta OpenSpec.

Sous-lot `requalify-ted-after-attested-source-advance`, code non attribué.

## Qualification CCAB

Incident `CCAB-NV-SAME-VERSION-20261222`. Les neuf tests de requalification TED
et OpenSpec strict ont réussi (opérations 3277 et 3276). Les tests conservent
la réouverture à version identique, la préservation des migrations acquises,
le rejet des effets incertains et l’idempotence de la demande répétée.
Ils vérifient également les empreintes historiques reliées, la fusion du
worktree et le refus des blobs amont différents.
