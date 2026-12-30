## Contexte

Les archives `2026-11-27-link-blocked-runs-to-recovery` et `2026-12-07-resume-blocked-runs-after-delivered-recovery` conservent leurs parcours de liaison et de reprise de cycle pour les contrats de publication. Le cas couvert est un contrat de développement avec une reprise distincte déjà livrée.

## Décision

Réutiliser le vérificateur de livraison liée. Exiger une identité projet, change, compte et SID commune, un reçu de blocage immuable, un contrat de développement et la couverture des chemins et critères par le successeur clôturé. Sous verrou, enregistrer une clôture indiquant la provenance des preuves, sans créer de livraison ni d’installation.

## Validation

Vérifier le cas 633, une autre livraison compatible, les refus d’effets indéterminés et de divergence, ainsi que l’idempotence de la demande.
