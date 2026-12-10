## ADDED Requirements

### Requirement: Compatibilité de publication Docker GitLab par plateforme

CAB MUST activer la compatibilité de publication Docker exclusivement sur GitLab lorsque la version du serveur est strictement inférieure à 19.6, que la version BuildKit liée à l’image qualifiée est au moins 0.32.0 et que l’index source contient une attestation au format artefact OCI avec un sujet qui référence un manifeste de plateforme de cet index.

#### Scenario: Une condition est fausse ou non vérifiable

- **WHEN** la version GitLab, la version BuildKit liée au build ou l’attestation ne satisfait pas le prévol, ou quand sa preuve est indisponible
- **THEN** CAB conserve le parcours de publication standard et indique la condition dans le prévol.

#### Scenario: Builder confirmé pour l’image

- **WHEN** CAB a établi que le build de l’image a utilisé le BuildKit embarqué de Docker Engine
- **THEN** un moteur de build en version 29.7 ou ultérieure prouve le seuil BuildKit.
- **AND WHEN** le builder est externe
- **THEN** CAB vérifie la version propre du builder qui a produit l’image.

#### Scenario: Publication du manifeste d’une plateforme

- **WHEN** les trois conditions sont vérifiées et que l’index contient une plateforme de publication unique
- **THEN** CAB vérifie la disponibilité de `docker image push --platform` côté client et moteur avant tout envoi et refuse le push si elle est indisponible.
- **AND THEN** CAB publie le manifeste existant, préserve l’image locale et ses attestations, et confirme chaque tag attendu par le digest exact du manifeste original.
- **AND THEN** CAB conserve dans le reçu les versions observées, le digest de l’index source, la plateforme, le digest publié et le motif d’activation.

#### Scenario: Index contenant plusieurs plateformes

- **WHEN** les trois conditions sont vérifiées et que l’index contient plusieurs plateformes de publication
- **THEN** CAB exige une décision explicite avant toute publication limitée à une plateforme.

#### Scenario: Reprise limitée à GitLab après un résultat incertain

- **WHEN** une reprise GitLab est demandée après un push au résultat incertain
- **THEN** CAB réconcilie le même reçu sur les preuves du registre GitLab avant d’admettre une nouvelle demande ciblée.
- **AND THEN** une observation divergente ou insuffisante conserve la protection du reçu et CAB préserve les publications Forgejo et GitHub.
