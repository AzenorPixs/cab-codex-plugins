## ADDED Requirements

### Requirement: Admission de reprise après commit sur preuve stable

CAB MUST fournir un aperçu administratif sans effet puis contrôler son empreinte avant la continuation. CAB MUST journaliser l’interruption d’origine et l’admission distincte. Un identifiant de demande déjà admis MUST relire le reçu sans redéclencher le worker.

#### Scenario: Reprise idempotente

- **WHEN** le même administrateur relit une demande de continuation déjà admise
- **THEN** CAB restitue le reçu d’admission et la livraison courante, sans émettre une seconde continuation.
