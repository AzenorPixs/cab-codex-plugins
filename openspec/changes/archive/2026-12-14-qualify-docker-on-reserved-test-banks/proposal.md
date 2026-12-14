## Pourquoi

L’atelier isolé et le contrôle de finalisation local ne disposent pas du moteur Docker. Un contrôle de qualification doit pouvoir utiliser un moteur de test désigné par CAB, avec une preuve native liée à sa tentative et à ses sources.

## Ce qui change

- La qualification Docker devient une capacité explicite du banc réservé, utilisable sur un moteur Unix dédié ou partagé explicitement déclaré ou par le runner SSH d’un banc authentifié.
- Le même moteur ne peut être utilisé que par une session CAB à la fois. Les opérations Docker de construction et de publication utilisent le même verrou local.
- Le contrôle construit l’image depuis un contexte de lecture seule, démarre un conteneur temporaire et vérifie une API authentifiée depuis le banc.
- Le reçu lie le résultat et la restitution au RUN, à la tentative, à la révision et au bail. Les contrôles ordinaires conservent leur isolement.

## Capacités

- Modification de `external-test-execution` pour la qualification Docker déclarée et réservée.
