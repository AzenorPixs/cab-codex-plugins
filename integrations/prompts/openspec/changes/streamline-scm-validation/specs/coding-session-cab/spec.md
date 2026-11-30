## ADDED Requirements

### Requirement: Lectures réutilisables de SCM et SCMP
SCM et SCMP MUST conserver l’ordre initial de lecture applicable. Une source
déjà chargée et toujours vérifiée MUST être réutilisée. Les relectures MUST
viser les éléments modifiés, nouveaux, périmés ou douteux ; une régénération
de DEVOPS.md MUST imposer la relecture de ses éléments utiles.

#### Scenario: Source stable
- **WHEN** une nouvelle étape utilise une source déjà lue et toujours valable
- **THEN** l’agent réutilise cette connaissance sans relire tout le dossier

### Requirement: Preuves conditionnellement réutilisables
Les contrôles MUST identifier critères, entrées pertinentes, environnement,
commande, résultat et reçu. Une preuve MUST NOT être réutilisée si une entrée
directe ou transitive, une dépendance, l’environnement ou sa fraîcheur est
invalidé. L’admissibilité des reçus CAB MUST rester celle du protocole actif.

#### Scenario: Modification après un succès
- **WHEN** une modification affecte un contrôle déjà réussi
- **THEN** les preuves affectées sont invalidées et les contrôles nécessaires sont réexécutés

### Requirement: Validation finale sans répétition automatique
La validation globale finale MUST rester explicite et vérifier la couverture
des critères et l’intégration courante. Elle MAY réutiliser des résultats
encore admissibles, mais MUST exécuter les contrôles manquants ou invalidés.
Une assertion sur un ancien journal MUST NOT remplacer un test requis.

#### Scenario: Contrôles locaux encore valides
- **WHEN** les contrôles déjà exécutés couvrent une partie du bilan final
- **THEN** leurs résultats admissibles sont référencés et les compléments nécessaires sont exécutés

### Requirement: Livraison et clôture sans rejeu redondant
SCM et SCMP MUST préparer le cadrage et les preuves natives nécessaires avant
les essais. La livraison autorisée MUST utiliser un seul cycle DIU puis les
reçus terminaux applicables. Un effet acquis ou incertain MUST NOT être rejoué
pour enrichir une restitution. Les validations de sécurité MUST être conservées.

#### Scenario: Résultat de publication déjà prouvé
- **WHEN** un reçu autoritaire établit le résultat de la livraison
- **THEN** la clôture le référence sans relancer la publication ou créer un audit identique
