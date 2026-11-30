# Statistiques — Fraîcheur PLLM au démarrage initial

## 1. Identification et périmètre

- Projet : Pixs PROMPTS (`prompts`).
- Session : SCM directe, sans agent OpenCode ni télémétrie pilotée.
- Change : `limit-pllm-freshness-to-session-start`.
- Archive : `2026-10-26-limit-pllm-freshness-to-session-start`.
- Date de restitution : 26 octobre 2026.
- Référentiels autorisés : prompts pour les prompts ; template pour le protocole.
- Source des mesures : fichiers et sorties de contrôle réellement observés,
  détails et matrice documentaire dans [VALIDATION.md](VALIDATION.md).

## 2. Réalisation et fichiers

| Mesure | Valeur | Justification |
| --- | ---: | --- |
| Prompts pilotés modifiés | 11 | ACSP, ACSMP, CISMP, DOPP, GSCMP, ISMP, PPSCP, RCAMP, RSMP, SCMP, SPCMP |
| Autres documents modifiés dans prompts | 3 | INDEX.md, TECHNICAL.md, CHANGELOG.md |
| Documents modifiés dans template | 2 | ancien protocole local, CHANGELOG.md |
| Total de documents sources modifiés | 16 | 11 + 3 + 2 |
| Nouveaux fichiers dans l'état final OpenSpec | 8 | 7 fichiers dans cette archive, ce rapport compris ; 1 spécification canonique |
| Total des fichiers livrés ou modifiés | 24 | 16 + 8 ; les deux DEVOPS.md régénérés extérieurement sont exclus |
| Prompts directs modifiés | 0 | Empreintes des documents racine hors périmètre conservées |
| Copies consommatrices modifiées par l'agent | 0 | Source template seule ; copie locale prompts inchangée par empreinte |
| Fichiers de code applicatif modifiés | 0 | Périmètre exclusivement documentaire |

Les régénérations extérieures de DEVOPS.md dans les deux projets ont été
détectées, relues et conservées ; elles ne sont pas comptées comme travail
de cette session.

## 3. OpenSpec et validation

| Mesure ou contrôle | Résultat observé |
| --- | --- |
| Change traité et archivé | 1 |
| Tâches cochées sur preuves | 6 sur 6 |
| Exigences canoniques ajoutées | 5 |
| Scénarios documentaires | 9 |
| Blocs PLLM identiques | 11 sur 11 |
| Contrôles documentaires, périmètre et UTF-8/LF | Réussis |
| Validation ciblée stricte avant archive | Réussie |
| Validation globale standard avant archive | 1 réussi, 0 échoué |
| Validation globale stricte avant archive | 1 réussi, 0 échoué |
| Archivage et synchronisation canonique | Réussis ; 5 exigences ajoutées |
| Validation globale stricte après archive | 1 spécification réussie, 0 échouée |
| Bilan BLOCKER.md ou BLOCKERS.md dans cette archive | Aucun présent ; aucun nettoyage nécessaire |

Un premier contrôle strict a échoué sur une exigence trop longue. Le découpage
a corrigé ce diagnostic, puis les contrôles ont réussi. Les scénarios décrivent
le contrat ; ils ne sont pas présentés comme des tests d'un modèle en activité.

## 4. Activité des agents et décisions

Un agent Codex exécute SCM directement. Aucun sous-agent, RUN piloté, mandat
CAB ou sonde de session pilotée n'est créé. Le développeur a validé la
modification, son harmonisation et le cycle OpenSpec ; il a précisé les deux
référentiels uniques et le rôle des copies remplacées depuis leur référentiel.

| Mesure | Valeur | Motif |
| --- | --- | --- |
| Nombre exhaustif de messages et appels d'outils | N/A | Pas de collecte de télémétrie exhaustive dans cette session SCM |
| Durée de travail et durée d'attente | N/A | Pas de chronométrage fiable de la session |
| Tokens et coût | N/A | Mesures non fournies par les outils de cette session |
| Performances du modèle de codage | N/A | Aucun benchmark ni agent piloté exécuté |

## 5. Effets et limites de preuve

La qualification est documentaire. Aucun benchmark PLLM, prévol natif, test
CAB, service OpenCode, installation, Docker/LXC ou synchronisation externe n'est
exécuté par l'agent. Aucune activation en session existante n'est revendiquée.
Les étapes Git conditionnelles de SCM sont examinées après ce rapport et leur
résultat est restitué séparément ; l'archivage ne prouve pas leur réussite.
La propagation des copies des projets consommateurs reste une opération distincte.

## 6. Contrôle du rapport et clôture de l'archive

Contrôler les six sections, le décodage UTF-8 sans BOM, les fins de ligne LF,
les totaux 11 + 3 + 2 = 16 et 16 + 8 = 24, les six tâches cochées et les cinq
exigences avec neuf scénarios depuis les fichiers réellement présents.
Le change actif a disparu après archivage ; la spécification canonique existe.
La vérification de ce rapport ne relance ni archivage, ni modèle, ni synchronisation externe.
