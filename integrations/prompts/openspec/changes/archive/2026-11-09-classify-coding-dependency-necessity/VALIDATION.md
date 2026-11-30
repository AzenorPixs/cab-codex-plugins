# Contrôles de préparation — 9 novembre 2026

## Périmètre et état

Change `classify-coding-dependency-necessity`, code non attribué : préparé et
actif. La demande couvre proposition, conception, delta, tâches et suivi.
Aucune implémentation des nouvelles règles n'est réalisée ; aucune tâche de
réalisation n'est cochée et aucun archivage n'est prévu pour cette préparation.
La livraison documentaire SCM est distincte de l'adoption et de la réalisation
de la capacité. Version projet observée avant livraison : 1.0.9 ; cible 1.0.10.

## Critères de préparation

| Critère | Preuve et contrôle |
|---|---|
| Portée limitée à cinq prompts | Proposition, conception §4–5, première et cinquième exigences : CISM/CISMP, ISM/ISMP et ACSP |
| SCM/SCMP exclus sans modification indirecte | Nouvelle portée explicite ; delta uniquement ADDED ; comparaison des empreintes initiales des prompts et du canon |
| Trois qualifications distinctes de la satisfaction | Conception §1 et première exigence ; une même dépendance peut porter deux qualifications selon sa phase |
| Discernement fondé sur les faits | Conception §2–3 et deuxième exigence : besoin concret, critère, contrats, contrôles, risques, sources et justification synthétique |
| Autorité et obligations conservées | Scénarios obligation explicite, permission/réservation, risque irréversible et décision de l'orchestrateur |
| Réévaluation sans attente automatique | Quatrième exigence : reprise, changement de contrat/preuve/périmètre et frontière de consommation |
| Plan de réalisation exploitable | Sept tâches futures, trois unités provisoires, fichiers et contrôles identifiés dans tasks.md et conception §5–6 |
| Aucun succès d'implémentation inventé | Aucune tâche cochée ; aucun prompt modifié ; aucune synchronisation canonique ni archive |

Cette revue examine les prescriptions ; elle ne constitue pas quinze
exécutions de sessions LLM. Les tests de comportement et les versions des
cinq prompts seront traités lors de l'implémentation explicitement demandée.

## Validations exécutées

- `openspec validate classify-coding-dependency-necessity --strict` avec le
  binaire indiqué dans DEVOPS.md : réussi.
- `openspec status --change classify-coding-dependency-necessity --json` :
  quatre artefacts de planification présents, préparation complète. Les champs
  `isPlanningComplete` et `isComplete` de cette commande ne prouvent pas
  l'achèvement des tâches de réalisation.
- `openspec validate --all --strict` : 9 éléments réussis, 0 échec.
- Les contrôles finaux des liens, tâches, empreintes, encodage et périmètre
  sont exécutés avant livraison et restitués dans la session.

## Matrice documentaire

| Fichier | État dans cette préparation |
|---|---|
| AGENTS.md | Inchangé : autorisations, préparation OpenSpec et règles de preuve conservées |
| PROJECT.md | Inchangé : la capacité proposée n'est pas encore réalisée |
| TECHNICAL.md | Inchangé : le contrat actuellement livré reste applicable |
| BUILD.md | Inchangé : contrôles documentaires déjà définis ; qualification future décrite dans la conception |
| DEVOPS.md | Inchangé : aucun outil ni environnement modifié |
| DEVELOPMENT_MAP.md | Amendement limité à ce change actif et à son état préparé |
| README.md | Inchangé : aucune nouvelle capacité présentée comme livrée |
| CHANGELOG.md | Entrée 1.0.10 décrivant explicitement la seule préparation |
| INDEX.md et prompts | Inchangés : périmètre futur dans le change uniquement |
| openspec/specs/coding-session-coordination/spec.md | Inchangé : delta conservé dans le change actif |
| openspec/BATCH_CODES.md | Entrée provisoire sans code, attribution ultérieure par ACL |

## Préconditions et limites de la session

Inventaire initial SCM : dépôt propre sur main, sans modifications versionnées
ou non versionnées à inclure. Les seules écritures attendues sont ce change,
DEVELOPMENT_MAP.md, openspec/BATCH_CODES.md et CHANGELOG.md. La publication
des artefacts de préparation ne vaut ni réalisation ni archivage du change.
Les deux autres changes actifs restent inchangés.

SGS : moteur installé 2.4.43 vérifié ; contribution initialisée par blank().
L'identité native existe et sa borne de début est connue, mais sa métadonnée
de racine est `/home/devops/datas/template`, tandis que cette préparation
porte sur `/home/devops/datas/prompts`. Aucun rattachement natif concordant
n'est établi ; ne pas inventer de liaison ni annoncer la visibilité de cette
préparation dans le Web Monitor. Aucun état runtime CAB n'est créé pour ce
change ; nettoyage technique non applicable. Ni archivage ni arrêt pour
dépendance : le rapport statistique de change n'est pas déclenché.

## Résultat des contrôles finaux de préparation

Contrôles Python en mémoire réussis : cinq fichiers dans le change, six
exigences ajoutées, quinze scénarios, sept tâches futures ouvertes et cinq
liens locaux résolus. Trente-cinq documents suivis par empreinte restent
inchangés hors des trois amendements prévus ; SCM.md, SCMP.md et la
spécification canonique sont identiques à leur état initial. Encodage UTF-8,
fins LF, absence d'archive et périmètre des écritures vérifiés.
`git diff --check` réussi. Aucun test applicatif ou navigateur : non pertinent
pour une préparation documentaire sans modification de prompt ou de code.

## Réalisation — livraison 1.0.11

La préparation 1.0.10 ci-dessus reste historique. Le contrat est adopté et
réalisé dans CISM/CISMP 0.7, ISM/ISMP 0.6 et ACSP 0.6. Les trois
qualifications sont intégrées avant sélection/exécution/blocage, avec leur
fiche sourcée et les conditions de réévaluation. Les procédures terminales
existantes restent conservées. Les changements de SCM/SCMP sont exclus.

### Revue des quinze scénarios

| Scénario du delta validé | Prescription vérifiée dans les prompts réalisés |
|---|---|
| Même dépendance et deux phases | Service différable pour code/tests locaux et obligatoire maintenant pour intégration, état de satisfaction distinct |
| Application hors périmètre | Clause limitative aux cinq prompts et sous-jobs autorisés ; empreintes SCM/SCMP inchangées |
| Relation générique entre changes | Besoin consommateur et critère exigés ; relation seule insuffisante pour décider |
| Obligation explicite avant codage | Interdiction de rendre différable une obligation explicite avant cette phase |
| Permission ou réservation non accordée | Aucune permission simulée ni réservation contournée |
| Risque de reprise irréversible | Opération concernée suspendue pour effet irréversible ou risque non autorisé ; décision nécessaire |
| Service absent et tests locaux pertinents | Réalisation utile et vérifiable sur contrat établi ; contrôles réels différés |
| Donnée essentielle indisponible | Critère consommateur réel : opération reportée si prérequis obligatoire non satisfait |
| Contrat incertain | Investigation ciblée, aucune présomption de faisabilité ni contrat métier inventé |
| Passage du code local à l'intégration | Réévaluation avant consommation réelle ; report local sans permission permanente |
| Nouvelle preuve ou reprise | Historique daté conservé, réexamen après reprise ou changement de contrat/preuve/périmètre |
| Proposition du codeur piloté | ACSP propose qualification/risques/contrôles et attend validation et mandat ; CISMP/ISMP font valider par l'orchestrateur |
| Sous-job de sélection dans un cycle | Contrat conservé dans les sous-jobs autorisés CISM/CISMP, sans extension aux prompts autonomes |
| Partie locale achevée et intégration en attente | Preuves locales conservées, aucune coche globale ni intégration/archivage annoncé sans critères complets |
| Aucun travail utile restant | Examen des opérations et parties utiles avant décision terminale ; aucun réessai ou surveillance ajouté |

Cette revue compare les instructions effectivement écrites aux scénarios ;
elle ne représente pas quinze exécutions de sessions LLM. La qualification
opérationnelle de tous les modèles reste distincte des preuves documentaires.

### Contrôles de réalisation exécutés

- OpenSpec strict du change : réussi ; global strict : 9/9, sans échec.
- Contrôles Python en mémoire : cinq versions attendues, noyau identique dans
  les cinq prompts, héritage direct/piloté, clauses de décision terminale et
  points d'entrée vers qualification/bilan vérifiés.
- Comparaison des empreintes initiales : SCM.md et SCMP.md identiques ; les
  autres prompts hors cible et les documents hors périmètre sont préservés.
- Canon initial inchangé avant synchronisation ; sa conservation et les seuls
  ajouts du delta sont vérifiés après l'archivage.
- UTF-8/LF sur 18 fichiers du périmètre avant rapport final : réussi.
- git diff --check : réussi. Aucune dépendance, installation, migration,
  modification d'infrastructure, exécution applicative ou navigateur requise.

### Matrice documentaire de réalisation

| Document | État et preuve |
|---|---|
| AGENTS.md | Inchangé : autorisations et priorités restent applicables |
| PROJECT.md | Mis à jour : section dédiée à la portée des cinq prompts |
| TECHNICAL.md | Mis à jour : nécessité distincte de disponibilité, risques et réévaluation |
| BUILD.md | Mis à jour : revue des quinze scénarios et limites documentaires |
| DEVOPS.md | Inchangé : aucun changement d'outil ou d'environnement |
| DEVELOPMENT_MAP.md | Amendement ciblé au change, état, preuves et chemin d'archive |
| README.md | Mis à jour : résumé de la règle et de son périmètre |
| CHANGELOG.md | Entrée 1.0.11 avec les cinq versions et exclusion SCM/SCMP |
| INDEX.md | Section limitée aux cinq prompts, sans nouvelle règle commune à SCM/SCMP |
| Canon de coordination | Synchronisation des six exigences ajoutées seulement, à vérifier après archivage |
| Registre des codes | Suivi de ce seul change sans attribution ou renumérotation |

La tâche de finalisation distingue désormais le contrôle d'éligibilité
(prouvable avant archivage) des effets de synchronisation, archivage et rapport
statistique (à constater après exécution). Ces effets restent obligatoires et
leur preuve conditionne la clôture ; aucune coche anticipée ne les remplace.
La source native reste rattachée au workspace template indiqué dans le bilan
initial ; aucune liaison runtime CAB concordante avec prompts n'est inventée.
Le rapport de change à l'archivage utilise le moteur SGS installé et les seules
preuves disponibles ; les mesures natives non collectées restent indisponibles.

### Effets de finalisation vérifiés

Archivage OpenSpec réussi sous le dossier daté du 9 novembre 2026 ; six
exigences ajoutées et aucune modifiée ou supprimée. Comparaison des corps des
neuf exigences initiales : identiques après synchronisation. Rapport SGS
individuel créé et relu : six sections, candidat adjacent nettoyé. DELTA a
refusé le registre global incompatible ; couple conservé, reconstruction SGS
à mandater séparément. Aucun bilan de blocage à nettoyer, aucun état runtime
CAB créé. Carte et registre liés à l'archive, sans attribution de code.
La livraison prévue utilise DIU pour prompts 1.0.11, après contrôles et
réconciliation de l'inventaire ; les résultats distants sont vérifiés séparément.
