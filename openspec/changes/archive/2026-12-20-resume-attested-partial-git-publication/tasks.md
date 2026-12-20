# Tâches

- [x] Qualifier un sous-ensemble de forges déjà attestées sans rejouer leurs envois.
- [x] Retenter les écritures internes sur deadlock sans redispatcher Git.
- [x] Qualifier les régressions et vérifier la cohérence OpenSpec du correctif.

## Vérifications

- `STAGE-1235-7-attested-forges-runtime` : sept tests réussis dans l’atelier CAB. Le reçu d’un premier envoi est préservé, un autre contexte de forge est couvert, et les effets indéterminés et divergences sont protégés.
- `STAGE-1235-7-attested-forges-spec` : validation stricte du delta réussie.
- Le retour opérationnel CCAB doit être relevé sur le reçu d’origine 557 après activation.
