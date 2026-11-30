# Qualification — dépendances par opération

Date : 9 novembre 2026. Change : `scope-dependency-blocking-to-required-work`,
code non attribué. Session directe SCM ; aucun pilotage ni délégation.

## Résultat et limites

La revue documentaire et les contrôles structurels établissent la cohérence
des règles. Ils ne qualifient pas le comportement de futures sessions LLM
et ne prouvent ni intégration chez un consommateur ni livraison distante.
Version projet courante observée par extraction filtrée : 1.0.8 ;
livraison visée : 1.0.9. `project.env` n'est pas modifié directement.

## Scénarios examinés sur le contrat

| Cas | Décision attendue et vérifiée dans les règles | Sources |
|---|---|---|
| Service API absent, contrat entrées/sorties/erreurs validé | Réaliser client et tests locaux conformes ; intégration réelle en attente | Portée opérationnelle des neuf prompts ; delta « Client API avant disponibilité du service » |
| Change fournisseur ouvert | Ne pas exiger sa clôture pour une opération dont le contrat et les ressources suffisent | Sélection CISM/ISM/SPCM et leurs variantes ; delta « Fournisseur ouvert et contrat utilisable » |
| Dépendance transitive sans consommation locale | Aucune exclusion automatique du travail local | Contrat commun ; delta « Dépendance transitive sans effet local » |
| Schéma ou choix métier à inventer | Proposer la décision et attendre pour cette opération | Contrat commun ; delta « Contrat public à inventer » |
| Condition essentielle non vérifiable | Ne pas annoncer cette opération réalisable ; conserver les autres opérations prouvées | Contrat commun ; delta « Condition essentielle inconnue » |
| Ressource réservée ou permission manquante | Ne pas substituer une fixture à l'autorisation | Contrat commun ; delta « Permission ou réservation absente » |
| Tâche code + intégration | Conserver le code et les preuves locales ; laisser la tâche globale ouverte | Cycle des sept prompts d'implémentation ; delta « Tâche incluant réalisation et intégration » |
| Ancien bilan trop large, fournisseur toujours absent | Réévaluer les parties locales ; état partiellement réalisable possible sans déclarer le fournisseur disponible | ACL 0.11, RDB 0.2 ; delta « Reprise sans changement du fournisseur » |
| Aucune opération utile restante | Justifier tâches, parties utiles, prérequis internes et contrôles avant décision terminale propre au prompt | Contrat commun ; delta « Aucun travail utile restant » |
| Diagnostic ou préparation | Restituer les possibilités sans lancement de code ni reprise implicite | ACL/RDB/SPCM et leurs droits ; delta « Diagnostic sans droit d'écriture » |
| Découpage modifiant OpenSpec | Respecter les autorisations et conserver exigences, identifiants et preuves | Contrat commun ; delta « Découpage nécessitant un amendement OpenSpec » |

Il s'agit d'une revue des prescriptions, pas de onze exécutions applicatives.
Les versions sont SCM/SCMP 0.5, CISM/CISMP 0.6, ISM/ISMP 0.5,
SPCM/SPCMP 0.4, ACSP 0.5, ACL 0.11 et RDB 0.2.

## Contrôles exécutés

- OpenSpec strict du change : réussi après réduction de trois exigences trop
  longues ; la première tentative stricte avait échoué sur ces avertissements.
- OpenSpec `validate --all --strict` : 9 éléments réussis, 0 échec.
- Contrôles Python en mémoire : neuf copies identiques du contrat, onze versions,
  héritage des quatre couples, décisions terminales SCM/CISM/ISM conservées,
  coexistence développement local et intégration différée, références ajoutées
  et UTF-8/LF sur 23 fichiers : réussis.
- Relecture ciblée des variantes pilotées et du cycle : la partie utile peut
  avancer sans inclure l'opération bloquée ni cocher la tâche globale.
- Aucun test applicatif, navigateur ou build produit : non pertinent pour ce
  corpus documentaire. Aucun outil ou dépendance ajouté.

## Matrice documentaire

| Document | État et justification |
|---|---|
| AGENTS.md | Inchangé par ce change ; sections 5, 6, 7 et 21 déjà compatibles avec droits et preuves conservés |
| PROJECT.md | Mis à jour ; portée opérationnelle et limites d'autorisation |
| TECHNICAL.md | Mis à jour ; contrat et distinction des phases |
| BUILD.md | Mis à jour ; scénarios de qualification documentaire |
| DEVOPS.md | Inchangé ; inventaire des outils, aucune modification d'environnement |
| DEVELOPMENT_MAP.md | Amendement limité à ce change, état et preuves ; aucun code inventé ni reconstruction globale |
| README.md | Mis à jour ; comportement et limites de preuve |
| CHANGELOG.md | Entrée 1.0.9 et onze versions de prompts |
| INDEX.md | Synthèse et références sans nouveau processus |
| openspec/specs/coding-session-coordination/spec.md | Synchronisation prévue par archivage du seul change, contrats terminal et coordination conservés |
| openspec/BATCH_CODES.md | Entrée provisoire de ce change, attribution ultérieure par ACL |

## Inventaire préalable SCM et livraison

Les modifications préexistantes ci-dessous n'ont pas été produites par ce
change. Leur lien avec l'objectif présent n'est pas établi, sauf les fichiers
de prompts et références également amendés dans ce change. Le commit complet
SCM inclurait toutes les modifications versionnées recensées ; les éléments
non versionnés ne sont pas présumés inclus. L'accord d'inclusion de cet
inventaire reste à obtenir avant livraison. Les deux changes actifs
préexistants ne sont ni archivés ni modifiés par ce mandat.

- ` M` `.gitignore`
- ` M` `ACL.md`
- ` M` `AGENTS.md`
- ` M` `BUILD.md`
- ` M` `CHANGELOG.md`
- ` M` `CISM.md`
- ` M` `CISMP.md`
- ` M` `DEVELOPMENT_MAP.md`
- ` M` `DEVOPS.md`
- ` M` `DOP.md`
- ` M` `DOPP.md`
- ` M` `INDEX.md`
- ` M` `ISM.md`
- ` M` `ISMP.md`
- ` M` `PROJECT.md`
- ` M` `README.md`
- ` M` `SCM.md`
- ` M` `SCMP.md`
- ` M` `TECHNICAL.md`
- ` M` `openspec/BATCH_CODES.md`
- ` M` `openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/STATISTICS.md`
- ` M` `openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/VALIDATION.md`
- ` M` `openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/design.md`
- ` M` `openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/proposal.md`
- ` M` `openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/specs/orchestrated-pllm-session/spec.md`
- ` M` `openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/tasks.md`
- ` M` `openspec/changes/archive/2026-11-06-align-sgs-session-contracts/STATISTICS.md`
- ` M` `openspec/specs/change-sublot-normalization/spec.md`
- `??` `RDB.md`
- `??` `openspec/changes/add-blocked-dependency-review-prompt/`
- `??` `openspec/changes/archive/2026-11-08-register-direct-coding-sessions/`
- `??` `openspec/changes/archive/2026-11-09-complete-acl-substantive-review/`
- `??` `openspec/changes/archive/2026-11-09-complete-scm-dependencies/`
- `??` `openspec/changes/archive/2026-11-09-coordinate-coding-session-dependencies/`
- `??` `openspec/changes/archive/2026-11-09-prioritize-developable-coding-units/`
- `??` `openspec/specs/coding-session-coordination/`
- `??` `openspec/specs/direct-coding-visibility/`

## Lacunes de collecte

Moteur SGS CAB 2.3.10 vérifié par VERSION ; contribution initialisée avec
blank(), identité native disponible. Initialisation après lectures initiales :
borne native de début, compteurs exhaustifs, tokens, coûts, temps et quotas
indisponibles ; aucune mesure rétroactive inventée. L'import initial du wrapper
a échoué, puis blank() du module réel a été initialisé avec succès.
Le plugin installé n'expose ni la référence runtime-collection.md ni le script
cgpt-approval-bridge-direct.mjs annoncés par SCM ; la visibilité directe dans le
Web Monitor n'est pas établie. Correction distincte prévue après ce change.
Aucun état de runtime CAB n'a été créé ; nettoyage technique non applicable.

La commande diu n'est pas résolue dans l'environnement courant (command -v :
code 1) ; accès root non établi (id -u : 1000). Livraison à réconcilier et
préconditions à vérifier avant tout appel.


Complément : git diff --check réussi. Le chemin /usr/local/bin/diu est un
lien vers /root/diu/root-install-debian.sh ; sudo -n -l confirme les droits
NOPASSWD disponibles. La commande initialement non résolue reste accessible
par son chemin explicite sous le contexte autorisé, sous réserve de la revue
des effets et de l'accord d'inclusion de l'inventaire.

## Résultat après archivage

Archivage OpenSpec réussi le 9 novembre 2026, canon synchronisé : quatre
exigences ajoutées et une modifiée. Rapport SGS créé par le moteur ; six
sections et nettoyage du candidat vérifiés. Le premier appel CHANGE a refusé
les libellés agent null ; correction en N/A et nouvel appel réussi.
DELTA global a échoué : « Schéma de registre incompatible ; SGS manuel requis ».
Le couple global est préservé ; mandater SGS séparément pour le reconstruire.
Cette limite ne bloque pas l'archivage ni la livraison autorisée.

## Réconciliation et résolution du plugin

L'inclusion de l'inventaire complet, éléments non versionnés compris, et la
livraison 1.0.9 sont validées. L'état final correspond à cet inventaire et aux
fichiers prévus par le présent change ; branche main, tag v1.0.9 absent avant
livraison. Aucun fichier project.env versionné ; contrôles de secrets ciblés
sans restitution de valeurs sensibles.

La résolution effective par codex plugin list --marketplace cab_codex_plugins
--json annonce CAB/CABU 2.4.43 installés et activés. Le cache effectif contient
cgpt-approval-bridge-direct.mjs et skills/sgs/references/runtime-collection.md.
Import Node réel du module direct réussi : version 2.4.43, fonctions trackCodex
et finalizeDirect disponibles. Le catalogue de skills fourni au début du chat
référençait le cache 2.3.10, désormais absent. La lacune initiale ne décrit donc
pas l'installation courante ; les chemins effectifs sont maintenant utilisés.
Aucune recopie manuelle de cache ni mise à jour des services ; aucune modification
du dépôt CAB. La comparaison à la source CAB révèle des travaux de coordination
plus récents sous la même version, laissés intacts. Le moteur SGS effectif
2.4.43 confirme encore le refus du seul delta global pour registre incompatible.
