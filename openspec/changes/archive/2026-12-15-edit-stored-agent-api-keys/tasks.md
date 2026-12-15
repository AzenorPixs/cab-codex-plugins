## 1. Service administratif

- [x] 1.1 Consulter et remplacer une clé existante sous contrôle administrateur, avec le chiffrement TPM et sans exposer de secret dans les données publiques.
- [x] 1.2 Remettre la clé remplacée en attente de vérification et ignorer la fin d’un contrôle relatif à l’ancienne valeur.

## 2. Interface

- [x] 2.1 Ouvrir la fenêtre avec le crayon, afficher et masquer au clic, puis remplacer le secret en conservant la ligne et le fournisseur.

## 3. Qualification

- [x] 3.1 Qualifier les droits, la rotation et la projection sur des données isolées.
- [x] 3.2 Qualifier le parcours navigateur, le masquage et la cohérence OpenSpec.

## Sous-lots

| Repère provisoire | Tâches | Contrôle prévu |
| --- | --- | --- |
| edit-stored-agent-api-keys-service | 1.1, 1.2, 3.1 | API et PostgreSQL isolé |
| edit-stored-agent-api-keys-interface | 2.1, 3.2 | Chromium et OpenSpec |

## Preuves de qualification

- Service et projection PostgreSQL isolée, reçu CAB `STAGE-1173-11-api-key-data`, code 0. Le TPM utilise un double de test.
- TypeScript, Vite et parcours Chromium et Firefox sur l’application construite, reçu CAB `STAGE-1173-11-api-key-web`, code 0.
- Delta OpenSpec qualifié en mode strict avec `openspec validate edit-stored-agent-api-keys --strict`.
