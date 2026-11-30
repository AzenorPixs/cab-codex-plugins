# Intégrer PROMPT au catalogue CAB

## Why

Tools Codex 0.8.0 a retiré son distributeur PROMPT. CAB dispose du catalogue des procédures actives et de son protocole distribué. Il peut reprendre la commande en supprimant la dépendance au référentiel déclaré par chaque projet. RDB doit devenir invocable depuis ce point d’entrée.

## What Changes

- Distribuer PROMPT dans le paquet, la marketplace et les installations Codex CAB.
- Exposer une consultation authentifiée du catalogue de prompts et un CLI `cab prompt`.
- Fournir les métadonnées et le Markdown versionnés sans lancer la procédure ni écrire dans le catalogue.
- Préserver les alias, les variantes numérotées ainsi que les modes RDB et TED.
- Appliquer le même parcours aux renvois utilisés pendant l’exécution.

## Impact

La distribution ajoute une commande et un plugin. La phase suivante traitera le template et les copies des projets consommateurs.
