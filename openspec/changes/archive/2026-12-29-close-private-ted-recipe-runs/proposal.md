## Motivation

Le RUN QA-TED-CONCURRENT-LIVE-4310 a réussi son contrôle en candidat privé sur CAB 4.31.1 (reçu 3813). Le passage suivant imposait une bascule puis un report. Le registre a conservé la recette en clôture bloquée.

## Périmètre

Admettre explicitement les RUN directs de recette TED privée. Leur clôture en TERMINÉ repose sur les contrôles du même candidat, la restitution de l’atelier et le rapport canonique du RUN. CAB archive ensuite la session. Le moteur conserve la séparation entre preuve privée et service actif, ainsi que les protections des parcours avec bascule et des RUN historiques.

Les archives `enable-concurrent-ted-candidates`, `fix-private-ted-test-reservations` et `archive-attested-blocked-runs` sont conservées. Aucune migration PostgreSQL n’est requise.
