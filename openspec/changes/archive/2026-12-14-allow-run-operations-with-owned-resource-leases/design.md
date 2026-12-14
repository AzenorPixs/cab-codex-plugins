# Conception

La garde partagée distingue la révision d’un contrôle d’une transition qui
exige une restitution. La révision reste transactionnelle et tolère les baux
détenus par le RUN, indépendamment de leur type. La vérification des effets
non terminaux, l’autorité du codeur et l’empreinte du contrat précèdent la
mutation. Un contrôle courant réussi conserve sa protection.

La révision n’émet aucun effet sur la ressource. La relance normale utilise
le même RUN et sa tentative active, et produit une nouvelle preuve liée à la
nouvelle révision. L’acquisition exclusive, les protections de nettoyage et
les contrôles de libération des baux restent applicables à leurs frontières.

## Provenance

- `2026-11-14-recover-finalization-checks-autonomously` a introduit la révision
  bornée et les preuves versionnées. Requalifier le refus et la réussite autour
  du bail. Le contrat de preuves et les autres récupérations restent à la source.
- `2026-12-05-scope-resource-reservations-to-stage-attempts` a qualifié la
  concurrence, les transitions et la restitution. Réutiliser ces scénarios
  comme contrôles de non-régression. Les autres contrôles de tentative restent
  à la source.
- `2026-11-22-unify-resource-reservations` apporte l’identité et le registre
  communs. La migration, le renouvellement, les notifications et l’interface
  restent à la source.

Les trois archives sont conservées.
