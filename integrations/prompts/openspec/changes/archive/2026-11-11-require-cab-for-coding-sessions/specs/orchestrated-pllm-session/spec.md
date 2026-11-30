## MODIFIED Requirements

### Requirement: Prompts indépendants des solutions techniques
Les onze prompts pilotés MUST conserver leur contrat métier. ACSP, CISMP, ISMP
et SCMP MUST utiliser CAB ; les sept autres MUST conserver la résolution du
protocole du projet. Tous MUST rester indépendants des fournisseurs et modèles
et référencer le contrat technique distribué sans recopier ses transports,
commandes, routes ou procédures de maintenance dans les prompts.

#### Scenario: Consultation d'un prompt piloté
- **WHEN** un agent prépare une session pilotée
- **THEN** le prompt définit le travail métier et renvoie au protocole applicable, CAB obligatoire pour les quatre prompts de codage

### Requirement: Autorité du protocole et lecture préalable
Les agents de SCMP/CISMP/ISMP/ACSP MUST charger CAB distribué avant leur mandat.
Pour les autres prompts pilotés, les agents MUST résoudre le protocole via
AGENTS. Les références nécessaires MUST être connues sans fichier local imposé.
Une capacité essentielle absente MUST suspendre les opérations qui la requièrent
sans autorisation inventée ; toute propagation MUST être explicitement autorisée.

#### Scenario: Copie consommatrice à mettre à jour
- **WHEN** une copie consommatrice reste ancienne
- **THEN** la session conserve les sources désignées et ne réalise ni n’annonce une propagation sans mandat distinct

#### Scenario: Profil indisponible
- **WHEN** le profil CAB d’un des quatre prompts de codage est absent ou incompatible
- **THEN** la session signale l’exception et ne choisit pas de protocole alternatif pour commencer le codage
