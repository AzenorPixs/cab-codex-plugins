## MODIFIED Requirements

### Requirement: Codes et variantes de PROMPT
Le résolveur MUST admettre les codes actifs, les aliases GCM et GCMP vers GSCM et GSCMP, ainsi que CISMx, 1CISMx, CISMPx et 1CISMPx, avec un entier décimal ASCII positif sans zéro initial. Le préfixe 1 MUST conserver le RUN et borner le cycle à un change et sa clôture. RDB MUST se résoudre en mode direct.

#### Scenario: RDB direct et variantes historiques
- **WHEN** le développeur invoque RDB depuis un projet autorisé
- **THEN** le résolveur charge le Markdown versionné de RDB en mode direct, sans RUN
- **AND** 1CISMP3 conserve le RUN CISMP3 et une limite d’un change

## ADDED Requirements

### Requirement: Corpus livré sans TED

Le corpus distribué par CAB MUST exclure le prompt TED et son entrée d’index.

#### Scenario: Examiner le corpus de la livraison CAB

- **WHEN** le paquet CAB est construit
- **THEN** le corpus distribué ne contient ni le document TED ni son entrée d’index
