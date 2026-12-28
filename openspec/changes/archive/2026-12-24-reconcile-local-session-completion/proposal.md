## Motivation

Une clôture locale peut conserver un index privé ouvert lorsque le journal
local a avancé par un autre RUN qualifié. Un cadrage mis en pause avant les
travaux peut aussi rester actif malgré la clôture locale du successeur.

## Périmètre

Étendre la réconciliation existante aux avances locales attestées du journal.
Permettre au propriétaire de terminer un cadrage direct remplacé avant
implémentation, sur aperçu vérifié et avec conservation des preuves.

Qualification CCAB sur HVP1 dans une instance PostgreSQL et des dépôts Git
temporaires. Aucun effet sur les RUNs déclarants, le service ou les forges.
