## Décisions

Le parcours GitLab partage la même décision de prévol pour les publications manuelles et les livraisons. La décision relie l’image qualifiée à son index et à des preuves de build. Elle vérifie le sujet dans le manifeste OCI de l’attestation. En cas d’incertitude, CAB expose la condition concernée et conserve le parcours standard.

La publication limitée utilise le manifeste de l’index source et vérifie le support de l’option côté client et moteur avant le push. CAB confirme chaque référence par son digest. Une sélection multiarchitecture requiert une décision explicite avant tout envoi limité.

Le reçu conserve les preuves du prévol et leur résultat. La réconciliation conserve le reçu initial et lit les références du seul registre GitLab. Toute reprise utilise une nouvelle demande ciblée après la levée de la protection du reçu précédent.

## Validation

Les essais contrôlent les seuils, l’identité et le sujet de l’attestation, la décision de plateforme, les digests, le reçu incertain et les deux autres forges. La qualification après activation utilise un registre de test, puis vérifie la possibilité d’une reprise de popeniam sur GitLab seul.
