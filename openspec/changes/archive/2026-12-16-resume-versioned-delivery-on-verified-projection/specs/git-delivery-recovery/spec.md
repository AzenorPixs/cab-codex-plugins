## ADDED Requirements

### Requirement: Reprise automatique d’une projection locale versionnée attestée

Pour une livraison versionnée arrêtée après commit avant tout effet aval, CAB MUST reprendre le même reçu lorsque la projection locale concorde avec le commit et les préimages attestées. CAB MUST conserver une sauvegarde durable avant toute écriture et MUST NOT rejouer le commit ni un effet aval incertain.

#### Scenario: Projection prouvée après interruption
- **WHEN** les préimages, la fusion, le tag, l’index, les réservations et les étapes aval concordent
- **THEN** CAB MUST vérifier sous verrou chaque préimage enregistrée et une fusion à trois voies identique au blob publié
- **AND** CAB MUST reprendre uniquement la projection restante et les étapes aval vierges sur le reçu d’origine
- **AND** CAB MUST retrouver les sauvegardes déjà établies après une interruption.

#### Scenario: Projection non prouvée
- **WHEN** un fichier, une référence, une réservation ou un effet aval contredit la preuve attendue
- **THEN** CAB MUST préserver les contenus, maintenir la protection du reçu et exposer le motif disponible.
