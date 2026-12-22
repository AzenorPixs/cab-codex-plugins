## Réalisation

- [x] 1. Prendre en charge l’amendement idempotent d’un report Web TED avant publication.
- [x] 2. Reconnaître les migrations acquises à la reprise et renouveler la preuve sur CABU.
- [x] 3. Qualifier les deux bases de reprise et les protections du candidat.

Sous-lot `requalify-reported-ted-before-publication`, code non attribué.

Les cinq scénarios sont attestés par le contrôle CAB
`STAGE-1246-7-ted-reported-requalification`. La recette couvre la conservation
des preuves à version identique, la réintégration sur une nouvelle base, le
refus de dérive et l’observation des migrations acquises. La reprise du RUN
déclarant après activation reste suivie dans CCAB.

## Suite de la qualification de reprise

Le correctif `requalify-ted-after-attested-source-advance` reprend le scénario
de mise à jour CAB pour qualifier une chaîne de reports et une avance Git
vérifiées. Les tâches et preuves initiales restent attachées à ce change.
