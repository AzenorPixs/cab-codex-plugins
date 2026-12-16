## ADDED Requirements

### Requirement: Empreinte du fichier de licence

La projection PostgreSQL `licence` MUST enregistrer le SHA-256 des octets de chaque fichier Markdown fourni. La resynchronisation MUST détecter une modification à taille et date de fichier identiques. Les compteurs et l’empreinte MUST provenir du même contenu. La projection MUST conserver la cohérence du lot si une lecture ou une synchronisation concurrente échoue.

#### Scenario: Modifier un fichier de licence

- **GIVEN** la ligne de la licence possède une empreinte initiale
- **WHEN** les octets du fichier changent et que CAB resynchronise le catalogue
- **THEN** l’empreinte persistée correspond au nouveau fichier, même si sa taille et son horodatage sont identiques

#### Scenario: Corriger une métadonnée

- **WHEN** seules les métadonnées versionnées sont corrigées
- **THEN** CAB actualise la projection et conserve l’empreinte du fichier

### Requirement: Provenance historique des licences

CAB MUST documenter la source des années, périodes et versions ajoutées pour une variante. CAB MUST distinguer l’année d’origine de la première attestation disponible. CAB MUST afficher la version officielle attestée indépendamment du numéro du logiciel et du numéro de répertoire de licences.

#### Scenario: Présenter l’origine ou une attestation

- **WHEN** une source identifie l’année d’origine ou une période d’origine pour la licence
- **THEN** le tableau l’affiche dans la colonne Année
- **AND** lorsque seule une première attestation est documentée, le tableau la présente en tant que telle

### Requirement: Hauteur de lecture de la licence

L’overview en lecture seule MUST employer la largeur et la hauteur disponibles de la fenêtre, à la marge du dialogue près. La zone de contenu MUST remplir l’espace restant entre le titre et la commande de fermeture. Les textes longs MUST défiler dans cette zone.

#### Scenario: Lire une licence longue

- **WHEN** l’utilisateur ouvre une licence longue sur une fenêtre étroite ou large
- **THEN** il peut faire défiler le texte jusqu’à la fin et accéder à Fermer
- **AND** Échap et Fermer rendent le focus à la licence sélectionnée
