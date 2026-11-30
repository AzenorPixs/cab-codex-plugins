# Consolider les règles pilotées dans le référentiel ACSP

Code de lot : code non attribué. Identifiant : `consolidate-piloted-rules-in-acsp`.

## Why

Le développeur a corrigé le référentiel : les règles pertinentes du fichier
ASCP.md créé à tort dans template doivent relever de prompts/ACSP.md.
Il a explicitement confirmé l'utilisation d'ACSP.md et la suppression de
la copie template avec correction des renvois. Cette correction accompagne
le mandat SCM + CI/CD en cours, sans déplacement des choix techniques CAB.

## What Changes

- ACSP 0.13 vers 0.14 : source résolue via DEVOPS/index, validation initiale
  des écritures OpenSpec, délégation révocable et récupération sans rejeu incertain.
- Conserver le mandat autonome, les exceptions, la revue finale et le rôle
  propre du codeur ; ne pas importer de validation intermédiaire historique.
- Aligner l'index, README, CHANGELOG et la capacité coding-session-cab.
- Livrer le projet prompts de 1.0.20 à 1.0.21 ; la suppression chez template
  relève d'un change distinct autorisé et de sa livraison propre.

## Capabilities

### New Capabilities

Aucune.

### Modified Capabilities

- `coding-session-cab` : référentiel du cadrage codeur, validation initiale
  des écritures déléguées et récupération bornée.

## Impact

Corpus documentaire ; aucun prompt n'est exécuté par sa modification.
Les autres prompts et les deux changes actifs préexistants sont préservés.
CAB distribué garde son autorité, sans copie de ses procédures techniques.
Aucun code de lot n'est attribué ni consommateur propagé implicitement.
