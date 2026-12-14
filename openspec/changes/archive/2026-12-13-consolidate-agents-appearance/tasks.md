## Réalisation et vérification

- [x] 1. Inventorier et regrouper les règles d’apparence et tracer les preuves historiques.
- [x] 2. Retirer le titre principal de l’accueil sur le portail CAB actif via TED.
- [x] 3. Vérifier les cartes et leurs états, le menu latéral et les titres des autres vues, puis reporter la source qualifiée.

## Vérifications

La révision Web TED `04d8cacbbea7254e446b6b36a4d89212fb1c7ccf8420404b93bb3e46f1aa65e9` a été servie par le portail CAB 4.15.1. Chromium a vérifié l’accueil à 390, 768, 1366 et 1920 px sur les ressources HTTP actives, avec des réponses de recette pour les données d’agents. Le menu, les trois cartes et leurs états sont présents. Les trois titres de fiche et le titre d’Administration Agents sont confirmés.

CAB a vérifié OpenSpec et le bundle de la révision active, puis attesté le report de `frontend/src/Administration.tsx` sous l’empreinte `86e194713b3cb8caf267e06ff4e53ffbcef7db1ca7f44a55e02b07cae404e0e3`.
