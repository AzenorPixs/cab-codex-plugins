# Réévaluation des dépendances bloquantes

Version : 0.0.2

## Objectif et mode d’exécution

Analyser tous les changes ouverts du projet cible arrêtés pour dépendances
insatisfaites et identifier ceux dont une session de codage pourrait reprendre
sur la base des preuves actuelles. Produire une synthèse argumentée en français.

RDB est un diagnostic direct, exécuté dans la conversation courante, sans
variante pilotée dédiée. Lire ou recommander RDB ne l’exécute pas.
Résoudre le dossier des prompts et son index depuis les cadrages d’environnement applicables du projet
cible ; lire intégralement la révision active avant son exécution.

## Paramètres et sources

- Racine : répertoire réel du projet cible, vérifié, sans chemin d’hôte imposé.
- Périmètre : tous les changes ouverts sous `openspec/changes/`, hors `archive/`.
- Date d’analyse : date et heure observées, avec fuseau.
- Restriction explicite éventuelle : l’appliquer et annoncer une couverture partielle.

Lire uniquement les sources nécessaires dans cet ordre : `AGENTS.md`,
`PROJECT.md`, `TECHNICAL.md`, `BUILD.md`,
`DEVELOPMENT_MAP.md` pour les lots et dépendances concernés, puis
`openspec/config.yaml`, spécifications et changes applicables, conventions,
code et documentation pertinents. Consulter `openspec/BATCH_CODES.md`
s’il existe ; conserver les codes attestés, sans en attribuer.

La carte reste une synthèse subordonnée aux sources de vérité. Si elle est
absente, vide ou réduite à un squelette, le signaler et recommander ACL sans
le lancer ; poursuivre avec les preuves accessibles sans remplir la carte.
Un fichier inaccessible reste non vérifiable. Signaler les contradictions
et les résoudre avant d’utiliser les informations concernées ; sinon garder
la conclusion indéterminée.

## Autorisations et limites

L’invocation de RDB autorise uniquement l’analyse en lecture seule et sa
restitution dans la conversation. Ne créer ni modifier aucun fichier, rapport,
checkpoint, réservation ou élément OpenSpec. Ne cocher aucune tâche,
ne supprimer aucun bilan de blocage et ne rouvrir aucune archive.

Respecter les exclusions et règles sur les secrets d’`AGENTS.md` ; ne pas
lire d’état privé CAB ou OpenCode. N’inspecter l’état Git que sur demande
explicite. Ne lancer ni test applicatif, construction, installation, service,
commande réseau, déploiement, opération Git d’écriture ou commande susceptible
de produire un artefact. Une vérification nécessitant ces effets reste
`NON VÉRIFIABLE` avec le contrôle futur nécessaire.

Ne démarrer ni reprendre aucune session, agent ou RUN. Une pause explicite,
une décision réservée au développeur et une réservation active restent
applicables même si une dépendance technique est satisfaite. RDB ne surveille
pas les dépendances et ne programme aucun réessai automatique.

## 1. Inventaire exhaustif des changes ouverts

Recenser tous les dossiers de changes ouverts du périmètre, sans se limiter
à ceux cités dans la carte, aux plus récents ou à une limite arbitraire.
Examiner leurs artefacts accessibles, notamment `tasks.md`, les bilans de
clôture et les liens de reprise. Rechercher en priorité `BLOCKERS.md` dans
chaque dossier ; reconnaître aussi `BLOCKER.md`, `blocker.md` et les variantes
de casse des noms singulier/pluriel. Consigner les chemins exacts ; ne pas
renommer les fichiers. Plusieurs bilans pour un change forment un seul candidat :
les rapprocher et signaler toute divergence sans choisir silencieusement.

Pour chaque change, relever identité, code attesté ou « code non attribué »,
état ouvert, fichier de blocage présent, absent ou non vérifiable, et preuve
d’un arrêt pour dépendance insatisfaite. Un fichier nommé blocker ne suffit
pas à établir ce motif : distinguer dépendance de développement, validation,
livraison ou activation, erreur locale, pause volontaire et autre décision.

Si un arrêt pour dépendance est attesté sans fichier de blocage, inscrire
`BILAN DE BLOCAGE MANQUANT`. Exploiter les autres preuves accessibles sans
inventer de conditions de reprise et préciser les informations manquantes.
Ne pas créer ce fichier. L’absence de bilan seule ne prouve ni arrêt,
ni dépendance satisfaite, ni reprise possible. Signaler séparément les changes
sans arrêt attesté et les exclusions motivées. Si OpenSpec est absent ou
inaccessible, expliciter la limite ; ne pas annoncer zéro change vérifié.

## 2. Comparaison des dépendances passées et actuelles

Appliquer la [méthode de décision par candidat](SCM.md#méthode-de-décision-par-candidat)
pour la fiche, le classement par phase et la justification du contrat.
Ce renvoi ne lance pas SCM et n'importe aucune autorisation ni sa CI/CD ;
les décisions de sélection et de clôture restent celles du présent processus.

Pour chaque candidat, relever la date et le motif d’arrêt, les tâches
restantes, chaque dépendance bloquante, sa phase, le constat et la preuve
historiques, ainsi que la condition vérifiable de reprise. Si une information
manque ou si les tâches ont évolué, l’indiquer et rapprocher le périmètre actuel.

Vérifier chaque condition par des lectures locales ciblées des sources qui
font autorité et des preuves accessibles. Mutualiser une vérification commune
à plusieurs changes, en conservant sa portée pour chacun. Suivre les
dépendances transitives pertinentes ; signaler les cycles sans boucle infinie.
Une dépendance réalisée dans un autre projet inaccessible reste non vérifiable ;
ne pas étendre le périmètre de consultation sans autorisation applicable.

Qualifier chaque dépendance `SATISFAITE`, `NON SATISFAITE` ou
`NON VÉRIFIABLE`, avec source, date de la preuve, date de consultation et
portée. Une déclaration, une case cochée, un archivage, un fichier présent
ou une modification postérieure à l’arrêt ne démontrent pas à eux seuls
la qualification, la livraison, l’activation ou la disponibilité requise.
Une preuve historique ne démontre pas automatiquement l’état actuel ;
en apprécier l’applicabilité et les éventuelles invalidations. Ne pas annoncer
de nouveau test réussi ni de disponibilité opérationnelle sans observation.

Réévaluer aussi la portée du motif historique : une dépendance encore
non satisfaite peut ne bloquer que l'intégration. Pour chaque tâche et partie
utile, distinguer conception, réalisation, tests locaux, intégration et validation
finale ; identifier l'élément effectivement requis et le contrat validé.
Rechercher la réalisation locale et les contrôles possibles sur ce contrat,
avec doubles ou fixtures conformes lorsque les critères le permettent, sans
les exécuter dans RDB. Ne pas exiger la clôture du fournisseur ni inventer
un contrat, une permission ou une disponibilité. Conserver les critères globaux
et les tâches incomplètes ; restituer les preuves locales et les phases en attente.
Examiner parties utiles et prérequis internes autorisés avant `TOUJOURS BLOQUÉ`,
avec les raisons démontrées pour chaque opération restante. Une analyse
incomplète reste non vérifiable. Une reprise partielle peut être proposée sans
changement de l'état du fournisseur ; elle ne vaut ni autorisation ni reprise.

Rechercher aussi les nouveaux blocages affectant les tâches envisagées.
Déterminer quelles unités restantes sont effectivement accessibles, sans
assimiler dépendances satisfaites et validation globale réussie.

## 3. Classement et recommandation de reprise

Utiliser les états déjà définis par les prompts de codage :

| État | Critère |
|---|---|
| `FINALISABLE` | Toutes les dépendances nécessaires aux travaux restants sont établies satisfaites et aucun autre blocage identifié n’empêche ces travaux ; les validations finales restent à exécuter. |
| `PARTIELLEMENT RÉALISABLE` | Au moins une unité restante précisément identifiée a les prérequis de ses opérations locales vérifiés, éventuellement sur contrat validé avec intégration différée ; d’autres restent bloquées ou non vérifiables. |
| `TOUJOURS BLOQUÉ` | Aucune unité restante n’est démontrée accessible et les blocages établis suffisent à empêcher les travaux envisagés. |
| `ÉTAT NON VÉRIFIABLE` | Les informations disponibles ne permettent pas de conclure, notamment pour une condition essentielle inconnue ou une preuve contradictoire. |

Une condition inconnue interdit une conclusion positive sur les tâches qui en
dépendent, sans masquer les unités indépendantes vérifiées. Distinguer pour
chaque candidat la réalisabilité technique, la disponibilité de la session et
l’autorisation de reprise. Une pause ou une réservation ne disparaît pas avec
le blocage technique ; ne pas présenter son travail comme libre ou autorisé.

Présenter d’abord les reprises envisageables puis les autres états, dans le
respect des priorités explicites. À priorité égale, privilégier les prérequis
vérifiés pour les opérations accessibles ; exposer séparément les dépendances
de finalisation et risques de reprise. Considérer l'effet de déblocage attesté
et une unité validable, sans score ni effort inventés ni pénalisation par le
seul nombre de dépendances futures.

Pour chaque reprise envisageable, préciser le change, les tâches accessibles,
les preuves à revalider et la prochaine décision. Si la session et son prompt
d’origine sont identifiés, proposer leur reprise après réconciliation, avec
leurs accords applicables ; ne pas proposer une session concurrente. Sinon,
orienter vers ISM/ISMP pour un change prêt identifié ou SCM/SCMP pour un
objectif borné explicite, après lecture intégrale du candidat. CISM/CISMP
reste une option de cycle soumis à sa propre sélection et à son périmètre.
RSM/RSMP traite les artefacts spécificatifs à corriger, pas une reprise de code.
Ne pas inventer d’identifiant de session ni de variante RDB pilotée.

## 4. Restitution obligatoire et fin

Restituer :

1. La date, la racine, le périmètre et les limites de couverture.
2. Les totaux de changes ouverts recensés, examinés et non examinés ; parmi
   les examinés, les bilans présents, absents et non vérifiables. Compter un
   change une seule fois malgré plusieurs bilans et séparer candidats et exclusions.
3. Un tableau par candidat : change/code, chemin du bilan ou manque,
   arrêt historique, dépendances, comparaison passé/présent, preuves datées,
   état actuel, tâches accessibles, pause/réservation et proposition de reprise.
4. Une synthèse explicite des changes pouvant envisager une reprise complète
   ou partielle, avec les conditions encore requises, puis ceux toujours bloqués
   ou indéterminés. Si aucun n’est démontré reprenable, le dire sans conclure
   qu’aucun ne pourra reprendre. Signaler tous les bilans manquants attestés.
5. Pour chaque candidat positif, une proposition d’invocation ciblée du prompt
   d’origine ou du prompt adapté, à demander explicitement, sans l’exécuter.

L’analyse est achevée lorsque la couverture, les preuves, les classements et
les limites sont restitués. Une couverture partielle reste déclarée partielle.
L’exécution de RDB n’autorise aucune reprise ni mise à jour des bilans.

Exemple : « Lance RDB selon RDB.md sur tous les changes ouverts de ce projet,
en lecture seule ; compare les dépendances des bilans de blocage aux preuves
actuelles et présente les reprises complètes ou partielles envisageables. »
