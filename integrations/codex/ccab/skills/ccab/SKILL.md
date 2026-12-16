---
name: CCAB
description: Déclarer et corriger les incidents CAB sous SCM/CICD, avec mandat porté par l’invocation CCAB.
---

# CCAB 3.5.0

## Mandat correctif de l'invocation

L'invocation explicite de CCAB, par son plugin, son skill ou sa commande,
vaut mandat développeur pour les correctifs CAB nécessaires au traitement
des incidents. Elle autorise leur cadrage et les écritures OpenSpec, le code,
les tests, les documentations et intégrations distribuées, puis SCM avec CICD
(commit, version, tag, envois et builds) et l'activation CABU nécessaire.
Ne pas redemander une confirmation générique pour chaque correctif, fichier,
écriture OpenSpec ou étape dans ce périmètre.

Les restrictions explicites du développeur, les permissions techniques,
les identités natives, les réservations, les effets UNKNOWN, les gels et les
reçus restent applicables. Un blocage technique ne se contourne pas en SQL
ou par un rejeu. L'invocation ne modifie pas le mandat métier d'un projet
déclarant et ne s'attribue pas implicitement ses fichiers préexistants.
Les actes hors de ce périmètre nécessitent leur autorisation propre,
avec leur motif précis. Le retour vérifié du déclarant reste obligatoire ;
la purge globale conserve sa demande explicite distincte.

## Exigences de qualification des correctifs

- **Agnostique.** Corriger le mécanisme commun. Qualifier le scénario signalé
  et au moins un autre contexte pertinent. Les identifiants, chemins et versions
  du RUN déclarant servent à reproduire et à vérifier.
- **Résilient.** Préserver l'état attesté, les reçus et leur provenance lors
  d'une interruption ou d'un échec partiel. Reprendre depuis le dernier état
  prouvé. Réconcilier un effet `UNKNOWN` sur preuves en conservant ses protections.
- **Idempotent.** Pour chaque opération à effet concernée, la même demande
  avec le même identifiant stable retrouve la même opération et son reçu,
  même après une réponse perdue ou en concurrence. Un identifiant réutilisé
  avec une intention différente est refusé avec un motif explicite.
- **Autonome pour CAB et le LLM.** CAB effectue les vérifications, transitions
  et reprises déterministes autorisées et expose l'état, le motif, les preuves
  et les actions admissibles. Le LLM poursuit dans le mandat acquis jusqu'au
  résultat vérifié ou à un blocage précis. Solliciter le développeur pour une
  décision nécessaire ou un acte hors mandat.
- **Permissif.** Accepter les variantes conformes et les états historiques
  compatibles. Poursuivre les actions indépendantes admissibles. Indiquer la
  condition qui suspend une action et appliquer à celle-ci les contrôles
  d'identité, de droits, de concurrence et d'effets incertains.

Pour chaque exigence, consigner le périmètre, le contrôle applicable et sa
preuve. Pour les opérations à effet, contrôler l'interruption après effet
partiel, la réponse perdue, les demandes simultanées et le maintien des
protections d'un effet `UNKNOWN`, selon les chemins concernés.

Utiliser le serveur MCP `cab` ou `/usr/bin/cab call` ; le service porte le registre.
Déclarer par `incident_report` avec projet, résumé et empreintes de preuves.
Consulter `/api/v1/incidents` dans le périmètre autorisé. Le responsable réclame
l’incident par `incident.claim` avec un bail et conserve le même claim.

Un correctif respecte son mandat SCM. Après qualification, livraison et CABU,
obtenir la vérification du déclarant, puis appeler `incident.resolve` avec les
preuves. `incident.purge` ne retire que les incidents résolus dont le claim
reste valide. Ne pas déduire la résolution d’une présence source ou d’un code0.

Réserver les seuls fichiers source à écrire maintenant. Après écriture,
utiliser `session_git_finish_write`. Les essais lisent sans bail et écrivent
leurs fichiers temporaires sous `/tmp` ou dans le banc Debian 13 prescrit.

Un claim expiré peut être renouvelé aussi pour RESOLVED : conserver son claim_id
et sa résolution, sans rouvrir l'incident. Qualifier chaque entrée corrigée,
faux positif ou déjà traitée avec ses limites ; ne pas appeler « réparée » une
cause historique inconnue. Le retour vérifié du déclarant reste nécessaire.

Sur demande explicite de vider toute la file, lire GET /api/v1/incidents :
incidents, total et snapshot_digest. Après résolution de toutes les entrées et
renouvellement des claims possédés, relire le snapshot puis appeler
incident.purge_all avec request_id stable, developer_authorized=true et
expected_snapshot_digest. Une entrée non résolue, un claim invalide ou un
snapshot périmé refuse la totalité du lot. Ne modifier ni RUN, accès ou SQL.
Après une réponse perdue, relire la file avant toute autre action.

La vérification du déclarant porte sur le symptôme et les critères de l'incident.
La fin du change métier du projet affecté n'est pas une précondition implicite :
une admission CAB réparée peut être vérifiée pendant que le codeur poursuit son
change. Réutiliser les retours déjà vérifiés et reçus historiques pertinents ;
ne pas rouvrir un RUN ni rejouer des travaux pour obtenir un nouveau message.
Pour un cas déjà soldé ou sans correctif reproductible, expliciter la classification
et les limites ; une cause initiale inconnue reste inconnue après nettoyage.

Pour un test sandbox UNKNOWN/ProcessLookupError, consulter d'abord la récupération
autonome CAB et son motif : elle constate l'arrêt sans reconstruire de réussite,
conserve le reçu original et libère uniquement les baux concernés sur preuves.
Ne pas demander une décision par opération admissible ni relancer la commande.
Un cas hors politique ou insuffisamment prouvé reste une exception documentée.
