# Mettre les prompts OpenSpec en conformité avec ACL

## Why

Les procédures qui déclarent ou modifient des changes n’appliquent pas toutes les mêmes règles documentaires. Les parcours de retrait et de refactorisation doivent conserver la traçabilité des codes, des sous-lots et des preuves historiques.

## What Changes

- Faire d’ACL la référence de maintenance pour les prompts qui écrivent dans OpenSpec.
- Vérifier le sort des repères et des preuves avant chaque retrait autorisé.
- Faire reprendre RCF et RCFP sur des preuves nouvelles, avec filiation explicite et sans remise à zéro de l’historique.
- Vérifier le corpus actif sous TED, puis reporter les révisions qualifiées et publier le change Git sous NV.

## Impact

- Prompts CAB actifs et distribués pour la préparation, la réalisation, la maintenance et la requalification OpenSpec.
- Capacités `prompt-dispatch-cab` et `system-platform`.
- Carte et registre des lots déjà exploitables, sur la seule entrée de ce change.
