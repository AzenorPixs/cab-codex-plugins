# Réviser un contrôle sous le bail du RUN propriétaire

## Problème

Lors de la vérification des logos CSS et HTML du RUN SCM-LOGOS-CSS-HTML-20261214,
le premier contrôle a terminé en échec. La garde de clôture a refusé la
révision de sa commande avec `closure-effects-protected` tant que le RUN
détenait son bail du portail.

## Résultat attendu

Le RUN propriétaire peut corriger puis relancer son contrôle récupérable
sans restituer sa réservation ni changer d’étape. La révision conserve le
bail, les critères et les reçus précédents. Les effets incompatibles en cours
ou indécis restent protégés. La clôture vérifie la restitution de la ressource.

## Sources

- `system-platform`, Contrat initial de finalisation autonome.
- `resource-reservations`, registre unifié et autorité du propriétaire.
- `publication-cycle`, Réservations exclusives par tentative d’étape.
