## 1. Contrat et admission

- [x] 1.1 Versionner le profil, rattacher les baux au RUN et à sa tentative et valider le lot exact à l’entrée.
- [x] 1.2 Couvrir les lectures seules et refuser les écritures et usages exclusifs sans bail de la tentative.

## 2. Restitution et compatibilité

- [x] 2.1 Restituer le lot sans notification aux passages, retours, reprises et à la clôture de l’étape 12.
- [x] 2.2 Préserver empreintes, index, protections des effets incertains et preuves de nettoyage.
- [x] 2.3 Vérifier le renouvellement, les avis d’échéance, le profil historique, Electric et le rattachement TED.

## 3. Qualification

- [x] 3.1 Exécuter les contrôles OpenSpec et les scénarios PostgreSQL de concurrence, reprise, nettoyage et clôture.
- [x] 3.2 Valider les parcours direct et piloté et la cohérence du protocole et de la documentation.

Preuve d’atelier du 5 décembre 2026, reçu
`stage-06-qualification-postgresql-ted-corrige`. PostgreSQL 17 a vérifié
la migration et les champs, les changements de tentative, les conflits,
la restitution de la projection sans avis à la frontière, la protection des
effets ouverts, la preuve de nettoyage et l’autorité du profil piloté.
Les trois tests unitaires existants réussissent. Le contrôle TED utilise
un déploiement temporaire et un adaptateur local de la lecture/écriture.
Le prévol du paquet installé a retourné `FALLBACK / ted-version-invalid`.
La fixture PostgreSQL historique est exclue des réservations de source par
le CAB installé. La qualification PostgreSQL utilise un banc isolé du RUN.

Le contrôle contractuel `STAGE-1020-7-reservations-unitaires` a été validé
par CAB avec le code 0. OpenSpec 2.2.0 valide le change en mode strict. Le
parcours d’archivage requalifie la révision après le déplacement des artefacts
et l’actualisation des spécifications canoniques.
