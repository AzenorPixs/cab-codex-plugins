## MODIFIED Requirements

### Requirement: Reprise bornée du commit non émis
CAB MUST inspecter et reprendre administrativement le même reçu PARTIAL dont le commit a échoué avant les références. Le CAS MUST lier RUN/SID/génération/acteur, état autorisé, projet, source, politique, HEAD/index/réservations et version. L’échec et son reçu MUST rester conservés ; seule une nouvelle tentative corrélée du commit MAY être admise. Version et projection MUST NOT être rejouées.

#### Scenario: Même livraison après conflit de version
- **WHEN** le commit est FAILED avant références et toutes les étapes aval restent non émises
- **THEN** CAB admet une nouvelle tentative corrélée après inspection et CAS exacts sans recréer une livraison

#### Scenario: État fermé, incertain ou protégé
- **WHEN** le RUN est CLOSED, BLOCKED ou FINALIZING, ou un effet est UNKNOWN, un bail ou une opération reste actif
- **THEN** CAB refuse la reprise et conserve tous les reçus et protections

#### Scenario: Réponse perdue ou appels concurrents
- **WHEN** la même demande est répétée après perte de réponse ou présentée simultanément
- **THEN** CAB retourne le même reçu sans déclencher une seconde tentative et refuse toute entrée différente sous le même identifiant

#### Scenario: Nouveau passage après commit récupéré
- **WHEN** la reprise réussit le commit d’une livraison suivie par un passage Publication déjà fermé
- **THEN** CAB crée un passage de reprise distinct et y rattache le commit récupéré avant toute opération aval
- **AND** la livraison, le passage en échec et les reçus antérieurs conservent leur identité.
