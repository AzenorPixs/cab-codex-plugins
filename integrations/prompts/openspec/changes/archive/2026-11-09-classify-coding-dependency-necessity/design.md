# Conception — appréciation argumentée des dépendances

## 1. Décision de nécessité distincte de la disponibilité

L'unité de jugement est le couple opération/phase, rattaché à une tâche et à
un critère concret. La dépendance conserve séparément son état observé
`SATISFAITE`, `NON SATISFAITE` ou non vérifiable selon la terminologie du prompt.
Une qualification de nécessité ne modifie jamais cet état.

| Qualification | Interprétation | Conséquence |
|---|---|---|
| `OBLIGATOIRE MAINTENANT` | L'opération requiert réellement le contrat, la donnée, la ressource, l'autorisation ou la preuve manquante | Reporter cette opération jusqu'à satisfaction ou décision autorisée ; continuer les autres travaux possibles |
| `DIFFÉRABLE` | La dépendance n'est pas nécessaire à l'opération courante, qui reste utile et vérifiable avec les éléments établis | Réaliser le périmètre local autorisé ; tracer la phase qui pourra exiger le prérequis et la condition de réexamen |
| `À DÉTERMINER` | Les sources ne suffisent pas à établir la nécessité, ou se contredisent | Mener une investigation ciblée ; réserver la décision nécessaire ; ne pas considérer l'opération dépendante comme autorisée ou faisable par défaut |

Différable signifie « non obligatoire pour cette opération maintenant ».
Ce terme ne supprime pas le prérequis du change et ne crée pas une obligation
future absente des critères. Si son utilité ne concerne qu'un périmètre futur
éventuel, le préciser et réexaminer à cette extension, sans inventer une phase.
Un même service peut être différable pour le code local et obligatoire pour
l'intégration. Aucun statut unique « dépendance facultative » ne s'applique
définitivement à l'ensemble du change.

## 2. Questions de discernement

Avant de bloquer ou de poursuivre, déterminer :

1. Quel résultat et quel critère consomment réellement ce prérequis maintenant ?
2. Une règle validée impose-t-elle explicitement sa satisfaction avant cette phase ?
3. Les interfaces, schémas, comportements et données nécessaires sont-ils établis ?
4. Quel code utile et quels contrôles locaux pertinents sont possibles sans lui ?
5. Le travail introduirait-il un contrat inventé, une décision métier, un effet
   irréversible, un contournement de production ou une permission simulée ?
6. Quels risques de reprise subsistent, avec quelle limite et quel retour possible ?

La restitution contient seulement une justification technique synthétique,
ses sources et ses limites. Aucun score de confiance arbitraire, quota de
blocages ou démonstration de raisonnement interne n'est demandé. La seule
existence d'un fichier ou d'un test simulé ne démontre pas un contrat valide.

## 3. Fiche de décision minimale et réévaluation

Dans la conversation, le checkpoint ou le suivi déjà autorisé, conserver :

| Champ | Contenu attendu |
|---|---|
| Cible | Change, tâche ou partie utile, opération et phase |
| Besoin | Dépendance exacte, état observé, critère qui la consomme |
| Décision | Une des trois qualifications, justification et sources datées |
| Travail permis | Livrable utile, périmètre local, contrôles exécutables et différés |
| Risques | Reprise éventuelle, caractère réversible et limites connues |
| Réexamen | Phase/événement déclencheur et condition vérifiable attendue |

Conserver les décisions antérieures par entrées datées. Réévaluer avant une
opération consommatrice, à la reprise et lorsqu'un contrat, une preuve, une
décision ou le périmètre change. Une qualification différable n'est pas un
accord permanent. Les autres travaux ne sont pas arrêtés par une inconnue
locale ; l'enquête ne devient ni boucle d'attente ni prétexte à élargir le mandat.

## 4. Autorité et portée des cinq prompts

En CISM et ISM directs, l'agent prend cette décision technique dans le
périmètre validé. En CISMP et ISMP, l'orchestrateur valide la qualification
sur les éléments du codeur et autorise les mandats correspondants. ACSP
propose et exécute le mandat autorisé ; il ne dégrade pas seul un prérequis
réservé à l'orchestrateur. Une décision métier, une obligation explicite,
une permission ou une réservation ne deviennent jamais optionnelles par
appréciation technique. La question indispensable est soumise pour les seules
opérations concernées.

CISM/CISMP conservent ce contrat dans leurs sous-jobs autorisés. Cela ne lance
pas une autre session et n'étend pas le contrat des invocations autonomes
SPCM/SPCMP, RSM/RSMP ou autres. SCM/SCMP ne sont ni modifiés ni concernés par
les nouvelles exigences ; leurs règles actuelles restent intactes.

## 5. Plan de fichiers de l'implémentation future

| Fichiers | Évolution attendue |
|---|---|
| CISM.md, ISM.md | Introduire les trois qualifications avant sélection/exécution/blocage, leur fiche, les risques et le réexamen ; incrémenter les versions |
| CISMP.md, ISMP.md | Reprendre le contrat du direct et expliciter la validation de l'orchestrateur ; incrémenter les versions |
| ACSP.md | Fournir les éléments utiles et demander la décision de l'orchestrateur, sans auto-autorisation ; incrémenter la version |
| INDEX.md | Décrire le périmètre des cinq prompts sans généralisation à SCM/SCMP |
| PROJECT.md, TECHNICAL.md, BUILD.md, README.md, CHANGELOG.md | Mettre à jour uniquement les descriptions et contrôles affectés lors de la réalisation |
| openspec/specs/coding-session-coordination/spec.md | Synchroniser uniquement les exigences ajoutées à l'archivage éligible, avec leur portée explicite |
| DEVELOPMENT_MAP.md, openspec/BATCH_CODES.md | Maintenir les seules informations de ce change, sans attribution de code |

Les fichiers SCM.md et SCMP.md, leurs versions, exigences existantes et
procédures de livraison ne sont pas des cibles d'implémentation. La préparation
actuelle produit uniquement les artefacts du change, son suivi ciblé et une
entrée de changelog décrivant leur préparation.

## 6. Validation et retour

Contrôler les scénarios du delta : service absent avec contrat validé,
prérequis indispensable, relation générique, obligation explicite, contrat
inconnu, risque irréversible, permission/réservation, décision en pilotage,
réévaluation, tâche partielle, épuisement réel et exclusion SCM/SCMP.
Vérifier la concordance direct/piloté, l'encodage UTF-8/LF, les liens, les
versions futures et les validations OpenSpec strictes. Des contrôles
documentaires seuls ne qualifient pas le comportement de tous les LLM.

Évolution documentaire sans migration ni nouvelle dépendance technique.
Le retour consiste à retirer l'ajout lors d'un correctif autorisé, en conservant
les preuves et les critères des changes consommateurs. Aucun travail partiel
n'est supprimé pour rendre un bilan artificiellement conforme.
