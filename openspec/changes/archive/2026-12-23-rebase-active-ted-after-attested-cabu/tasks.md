## Réalisation

- [x] 1. Vérifier et réintégrer une génération TED pré-report sur CABU attesté.
- [x] 2. Séparer et conserver les points de restauration et les opérations successifs.
- [x] 3. Qualifier les refus, la reprise après réponse perdue et le delta OpenSpec.

Sous-lot `rebase-active-ted-after-attested-cabu`, code non attribué.

## Provenance

`requalify-reported-ted-before-publication` et `requalify-ted-after-attested-source-advance` fournissent les contrôles de provenance, d’empreintes et de qualification après CABU. Les reçus et les parcours après report restent aux archives d’origine. Ce change traite la génération active dont le report reste à effectuer.

## Qualification

Le reçu CAB `STAGE-1264-9-openspec` valide le delta strict. Le reçu
`STAGE-1264-9-active-ted-rebase` couvre la compilation Python et quinze
tests de reprise TED, dont six contrôles de la nouvelle voie avant report.
Les tests vérifient les préimages, le paquet et le schéma, la provenance de
la sauvegarde, la séparation des emplacements et l’absence de rejeu après
une perte de réponse. La vérification du RUN déclarant est postérieure à CABU.
