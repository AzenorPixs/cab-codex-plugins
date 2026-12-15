## MODIFIED Requirements

### Requirement: Administration des agents et des clés API

CAB SHALL proposer les rappels existants sous les blocs d’agents de /administration/agents et conserver leur configuration. La navigation Agents SHALL donner accès à l’accueil, aux clés API, aux fournisseurs et aux modèles.

#### Scenario: Ajouter et retirer une clé

- **WHEN** un administrateur sélectionne un fournisseur enregistré et valide une clé saisie dans le panneau d’ajout
- **THEN** CAB persiste la clé avec le même chiffrement TPM que les jetons de forge
- **AND** la liste, la projection Electric et les réponses de lecture ordinaires ne retournent ni la clé ni son texte chiffré
- **AND** les quotas et crédits inconnus sont affichés sans valeur numérique et la clé peut être supprimée par sa corbeille

#### Scenario: Consulter une clé enregistrée dans sa fenêtre d’édition

- **WHEN** un administrateur ouvre l’édition d’une clé depuis la colonne Actions
- **THEN** la fenêtre indique le fournisseur et le champ commence masqué, sans charger le secret
- **AND** le bouton œil demande le secret de cette clé à la lecture individuelle réservée aux administrateurs et sans mise en cache
- **AND** un second clic masque le champ et la fermeture de la fenêtre efface son contenu de l’interface

#### Scenario: Remplacer une clé enregistrée

- **WHEN** un administrateur enregistre une nouvelle valeur dans la fenêtre d’édition d’une clé
- **THEN** CAB chiffre la valeur avec le TPM et remplace le secret en conservant l’identifiant et le fournisseur
- **AND** CAB remet la clé en attente de vérification en réinitialisant les résultats propres à l’ancienne valeur
- **AND** un contrôle déjà lancé sur l’ancienne valeur ne peut plus publier son résultat

#### Scenario: Refuser l’accès à une clé enregistrée

- **WHEN** un utilisateur sans droits administrateur demande la lecture individuelle ou le remplacement
- **THEN** CAB refuse l’opération sans révéler le secret
