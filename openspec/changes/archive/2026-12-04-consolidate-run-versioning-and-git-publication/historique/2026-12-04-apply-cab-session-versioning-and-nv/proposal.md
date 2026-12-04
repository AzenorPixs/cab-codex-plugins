# Politique de version du RUN et mandat NV — code non attribué

## Pourquoi

Le versionnage relève du protocole CAB. Le développeur doit pouvoir conserver
la version courante en mandatant une session NV.

## Changements

- Porter le défaut de versionnage dans le mandat CAB et donner priorité au numéro explicite du développeur.
- Remettre à zéro toutes les composantes suivant l'incrément.
- Conserver la version et les tags sous NV, avec priorité à CICD et CICDF.
- Distribuer NV et déléguer le versionnage au protocole depuis le catalogue de prompts.

## Capacités

- system-platform
- action-catalog
