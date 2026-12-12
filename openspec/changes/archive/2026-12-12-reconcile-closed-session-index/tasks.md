## Réalisation

- [x] 1. Vérifier la clôture, l’identité et les chemins de l’index privé.
- [x] 2. Libérer uniquement l’index rapproché et conserver son instantané.
- [x] 3. Qualifier journal local, chemin archivé, preuve publiée et refus sur divergence.

## Vérifications

OpenSpec strict et quatre essais de projet indépendant ont réussi. Ils
vérifient le journal local rapproché, le déplacement d’une écriture
dans l’archive, l’attestation de publication et le refus sur divergence
locale, puis la libération en conservant l’instantané.
Reçus `STAGE-1131-8-closed-index-spec` et
`STAGE-1131-8-closed-index-runtime`.
