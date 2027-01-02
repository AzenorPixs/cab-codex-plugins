# DEVELOPMENT_MAP.md - Codex Approval Bridge

[allow-amending-run-browser-resources](openspec/changes/archive/2026-12-28-allow-amending-run-browser-resources/), code non attribué. Correctif CCAB du cadrage des navigateurs d’un RUN existant. Onze tests PostgreSQL réussis et OpenSpec strict contrôlé. Livraison, activation et retour via l’incident CCAB.

Version : 4.32.0

## Reprise d’un worktree après remplacement au prévol

[transfer-intact-worktree-after-preflight-replacement](openspec/changes/archive/2026-12-31-transfer-intact-worktree-after-preflight-replacement/), code non attribué. Correctif CCAB du transfert au successeur, sous vérification de l’annulation, de l’identité Git et des protections actives. La recette en atelier et la reprise du déclarant après activation ont leurs preuves propres.

## Identité PostgreSQL unique de CAB

[unify-cab-postgresql-account](openspec/changes/archive/2026-12-28-unify-cab-postgresql-account/), code non attribué. Le reçu CAB 3641 qualifie sur PostgreSQL 17 isolé l’installation, la conversion des rôles, les sauvegardes, le repli et la reprise Electric. La revue et l’archive sont consignées dans le RUN d’origine. La livraison et l’activation suivent les reçus CAB.

[rename-cab-postgresql-account](openspec/changes/archive/2026-12-28-rename-cab-postgresql-account/), code non attribué. Le change converge vers `cab` au premier démarrage et à la mise à niveau, avec conservation du rôle et du slot Electric. Les preuves attendues sont définies dans ses tâches.

[wait-for-cab-postgresql-sessions-before-rename](openspec/changes/archive/2026-12-28-wait-for-cab-postgresql-sessions-before-rename/), code non attribué. Correctif CCAB de l’attente des connexions PostgreSQL résiduelles avant le renommage et du diagnostic en cas de persistance. Le banc qualifie la reprise du slot Electric.

## Reprise de publication avant effet

[unify-unstarted-publication-recovery](openspec/changes/archive/2026-12-19-unify-unstarted-publication-recovery/), code non attribué. La reprise avant effet et les preuves du changelog sont qualifiées en atelier. La livraison et l’activation suivent les reçus CAB.

## Inventaire statistique et métadonnées des sessions

[protect-statistics-discovery-from-session-metadata](openspec/changes/archive/2026-12-14-protect-statistics-discovery-from-session-metadata/), code non attribué. Change archivé. Inventaire, rapports et projection Electric qualifiés. Livraison et activation à vérifier.

## Reprise Git post-commit sans changement de version

[recover-interrupted-git-publication-after-commit](openspec/changes/archive/2026-12-14-recover-interrupted-git-publication-after-commit/), code non attribué. Change archivé. Reprise du reçu 484 vérifiée sur les deux forges. Livraison pérenne et CABU à vérifier.

## Retrait d’un RUN remplacé au prévol

[remove-superseded-preflight-runs](openspec/changes/archive/2026-12-22-remove-superseded-preflight-runs/), code non attribué. Le remplacement explicite préserve les preuves du successeur et retire le RUN initial, son worktree et sa branche privée admissibles après livraison et clôture. Les quatre contrôles PostgreSQL et Git isolés suivent le reçu CAB du correctif CCAB.

## Présentation et code de lot des tableaux Sessions

[refine-session-tables-and-show-lot-code](openspec/changes/archive/2026-12-14-refine-session-tables-and-show-lot-code/), code non attribué. Change archivé. Révision active validée visuellement, contrôles techniques TED réussis et report vérifié.

[resume-blocked-runs-after-ted-restoration](openspec/changes/archive/2026-12-27-resume-blocked-runs-after-ted-restoration/), code non attribué. Reprise du même RUN direct après clôture bloquée et restauration TED attestée. Incident CCAB-TED-RESTORED-RUN-RESUME-20261227, OpenSpec strict et 28 tests PostgreSQL réussis. Livraison et activation à vérifier sur leurs reçus CAB.

## Plans TED PostgreSQL successifs

`close-private-ted-recipe-runs`, code non attribué. Clôture et archivage d’une recette privée sur les preuves du candidat, avec rapport canonique du RUN et restitution de l’atelier. L’activation et la recette installée suivent leurs reçus CAB.

`fix-private-ted-test-reservations`, code non attribué. Correctif du contrôle de réservation à l’admission et au lancement des tests d’un candidat TED privé. La recette sur le service installé suit le reçu CABU.

[requalify-concurrent-ted-candidate-on-changed-base](openspec/changes/archive/2026-12-31-requalify-concurrent-ted-candidate-on-changed-base/), code non attribué. Correctif CCAB de l’admission d’un candidat sur une base actualisée, avec fusion contrôlée et nouvelle qualification avant bascule.

[close-expected-exclusive-ted-preflight-refusals](openspec/changes/archive/2026-12-31-close-expected-exclusive-ted-preflight-refusals/), code non attribué. Correctif CCAB de clôture sur preuve d’une sonde TED au refus attendu, avec reçu d’origine conservé et sans rejeu.

`enable-concurrent-ted-candidates`, code non attribué. Préparation privée de révisions TED pour une même cible, admission ordonnée et bascule exclusive sous schéma PostgreSQL stable. Les reçus du RUN distinguent la qualification, la livraison CICDF et l’activation CABU. Voir le [contrat TED](openspec/specs/coding-session-autonomy/spec.md).

[requalify-ted-after-attested-source-advance](openspec/changes/archive/2026-12-22-requalify-ted-after-attested-source-advance/), code non attribué. Reprise d’une base de paquet attestée par des reports TED successifs et de sources fusionnées via CAB. Le retour déclarant suit le RUN d’origine après CABU.

[requalify-reported-ted-before-publication](openspec/changes/archive/2026-12-22-requalify-reported-ted-before-publication/), code non attribué. Requalification d’un report TED avec conservation des preuves et des migrations acquises, à version identique ou après CABU. Le retour sur le RUN déclarant est suivi par CCAB.

[amend-ted-postgresql-resource-framing](openspec/changes/archive/2026-12-21-amend-ted-postgresql-resource-framing/), code non attribué. Reprise, avant effet, d’une migration TED dont la clé de table manque au cadrage. L’incident CCAB-CAB-TED-RESOURCE-FRAMING-20261221-01 suit le retour sur le RUN déclarant.

[extend-ted-reversible-electric-plans](openspec/changes/archive/2026-12-15-extend-ted-reversible-electric-plans/), code non attribué. La qualification PostgreSQL et Electric (reçu CAB 2625) couvre la projection dédiée, la mise à jour et le retour des données dérivées autorisées. Le change `add-project-template-catalog` dépend de l’activation du moteur.

[generalize-ted-stateful-plans](openspec/changes/archive/2026-12-14-generalize-ted-stateful-plans/), code non attribué. Change archivé, quatre tâches validées. Prévol indépendant et plan déclaratif qualifiés sur deux migrations successives, avec lecture Electric. Livraison et activation à vérifier.

## Révision des contrôles sous une réservation du RUN

[allow-run-operations-with-owned-resource-leases](openspec/changes/archive/2026-12-14-allow-run-operations-with-owned-resource-leases/), code non attribué. Le contrôle CSS et HTML a été corrigé puis relancé avec les mêmes baux et la même génération du portail lors de la recette PostgreSQL isolée (reçu CAB 2520). La publication et l’activation suivent les reçus de livraison et CABU.

## Consultation depuis la racine native

[allow-native-root-prompt-catalog-read](openspec/changes/archive/2026-12-14-allow-native-root-prompt-catalog-read/), code non attribué. La consultation native sans grant couvre les prompts directs et pilotés du catalogue. Le RUN SCM-NATIVE-PROMPT-READ-20261214-01 a qualifié le catalogue et les refus d’effets en atelier (reçu 2513). La livraison, l’activation et le rejeu OpenIDM suivent leurs propres preuves.

[allow-ready-project-consultation-from-native-root](openspec/changes/archive/2026-12-11-allow-ready-project-consultation-from-native-root/), code non attribué. La spécification applique à DOP et à la lecture des métadonnées MCP la même vérification de la racine native des projets READY. Réalisation qualifiée en atelier par les reçus CAB 2318 et 2319. Livraison et activation à vérifier.

## Livraisons concurrentes d’un projet

[enable-concurrent-project-deliveries](openspec/changes/archive/2026-12-10-enable-concurrent-project-deliveries/), code non attribué. Réservations d’effet durables, candidats CICDF isolés et reprise sur preuves de la forge. La recette CAB 2232 exerce PostgreSQL isolé, un envoi Git local à réponse perdue et la protection des promotions obsolètes. Les reçus CICDF et CABU documentent la publication et l’activation.

## Consultation Codex des projets créés dans CAB

[automate-web-project-codex-read-access](openspec/changes/archive/2026-12-10-automate-web-project-codex-read-access/), code non attribué. Association Web–Codex vérifiée, attribution de consultation et rattrapage des projets prêts dans CAB. Recette PostgreSQL (2224), OpenSpec strict et build (2225), rendu Chromium (2226). La publication et l’installation suivent les reçus CAB.

## Suivi des tâches des RUN isolés

[project-worktree-run-progress-live](openspec/changes/archive/2026-12-09-project-worktree-run-progress-live/), code non attribué. Observation en direct du fichier de tâches du RUN et relais par son archive vérifiée après publication.

## Admission CABU après clôture

[reconcile-cabu-with-sealed-publication-evidence](openspec/changes/archive/2026-12-28-reconcile-cabu-with-sealed-publication-evidence/), code non attribué. L’admission CABU réutilise la preuve de publication du sceau et peut réévaluer un refus avant création de la demande d’activation.

## Alignement des branches de session

[retire-orphan-worktrees-after-successor-delivery](openspec/changes/archive/2026-12-28-retire-orphan-worktrees-after-successor-delivery/), code non attribué. Correctif CCAB du retrait guidé d’une copie sans propriétaire après vérification de la livraison du successeur, de la couverture OpenSpec et de la sauvegarde restaurable.

[require-worktree-retirement-before-session-archive](openspec/changes/archive/2026-12-28-require-worktree-retirement-before-session-archive/), code non attribué. Correctif CCAB du contrôle d’archivage définitif après retrait vérifié du worktree, avec un parcours conservant la copie d’un change ouvert.

[recover-worktree-access-in-place](openspec/changes/archive/2026-12-23-recover-worktree-access-in-place/), code non attribué.
Le RUN CCAB qualifie la préservation des droits lors d’une avance Git et la
reprise de Vérifications sur le même RUN par preuves. Les reçus attestent
séparément la livraison, l’activation et la reprise du RUN déclarant.

[resume-deferred-session-worktree-retirement](openspec/changes/archive/2026-12-22-resume-deferred-session-worktree-retirement/), code non attribué.
Complète le retrait après publication avec une intention persistante, la
reprise de projection après réservation étrangère et la vérification Git et
disque de la clôture du retrait. Les reçus CAB portent la recette isolée, la
publication et l'activation.

[align-cab-session-branches](openspec/changes/archive/2026-12-16-align-cab-session-branches/), code non attribué. Ce change couvre le retour Publication → Nettoyage →
Publication après fusion d’un worktree et archivage du change, l’alignement
manuel depuis l’aperçu Git et le compteur des branches locales. Les preuves
de recette, de livraison et d’activation suivent les reçus CAB.

converge-cab-session-worktrees, code non attribué, étend ce parcours aux
worktrees et rattachements résiduels. L’alignement réutilise les preuves de
restitution, protège les travaux en cours et expose les décisions sur le
même reçu. La recette couvre la convergence sur un dépôt isolé.

reconcile-integrated-worktree-content, code non attribué, affine les preuves
par fichier et les décisions groupées sur le reçu d’alignement.

guide-and-recover-branch-alignment, code non attribué, guide les choix
par branche et vérifie une copie de récupération avant suppression du
dossier du worktree et de sa référence.

fix-http-branch-alignment-request-ids, code non attribué, rétablit
l’ouverture et le nouveau reçu d’alignement sur HTTP non local. La
qualification Chromium porte sur les deux actions sans mutation Git.

fix-guided-worktree-retirement-owner-group, code non attribué, réutilise
le groupe POSIX résolu et reprend un retrait sans fusion après une avance
compatible de la principale, avec la sauvegarde du même reçu.

purge-backup-after-guided-branch-removal, code non attribué, prolonge
l’alignement guidé par une purge ciblée après retrait vérifié et sa
reprise sur le même reçu.

## Inventaire CICDF et GITF

`materialize-full-delivery-worktree`, code non attribué, matérialise la
capture intégrale, puis lie la fusion locale, le retrait vérifié et la
reprise de Publication au même reçu. La livraison et l’activation suivent
les reçus CICDF et CABU.

[enforce-no-required-worktree-for-full-delivery](openspec/changes/archive/2026-12-14-enforce-no-required-worktree-for-full-delivery/), code non attribué. GITF et CICDF dispensent le RUN de worktree privé obligatoire. Les candidats et les artefacts CICDF restent isolés. Recette CAB `STAGE-1154-8-recette-worktree` et validation OpenSpec stricte.

[exclude-closed-session-indexes-from-full-delivery](openspec/changes/archive/2026-12-09-exclude-closed-session-indexes-from-full-delivery/), code non attribué. Les index isolés des RUN clôturés sont conservés dans le registre et exclus d’une nouvelle livraison intégrale.

## Reprise d’une livraison CICD après commit

[resume-cicd-after-postcommit-deadlock](openspec/changes/archive/2026-12-21-resume-cicd-after-postcommit-deadlock/), code non attribué. Reprise soumise aux preuves du commit, du deadlock et de l’absence de dispatch aval. Livraison 561 comme cas déclarant.

## Clôture bloquée dans un worktree privé

[close-blocked-private-worktree-runs](openspec/changes/archive/2026-12-21-close-blocked-private-worktree-runs/), code non attribué.
Écriture et vérification des rapports depuis la source privée attestée. Incident CCAB-CAB-BLOCKED-WORKTREE-PATH-20261221.

## Reprise de la rétention GitHub après publication

[reconcile-confirmed-github-debian-retention](openspec/changes/archive/2026-12-31-reconcile-confirmed-github-debian-retention/), code non attribué. Reprise ciblée d’une rétention Debian sur un reçu dont la release est attestée. Incident `CAB-GITHUB-DEBIAN-RETENTION-646`. Contrôles ciblés et OpenSpec strict réussis en atelier CAB. Activation et retour sur 646 attendus.

## Réconciliation des worktrees avant Vérifications

[preserve-expired-write-recovery-after-worktree-reconciliation](openspec/changes/archive/2026-12-31-preserve-expired-write-recovery-after-worktree-reconciliation/), code non attribué. Reprise des baux après une réconciliation CAB attestée. Incident `CAB-RECONCILE-EXPIRED-BAIL-20261231`. Tests ciblés et OpenSpec strict réussis en atelier CAB, activation à vérifier.

[`fix-publication-closure-projection-call`](openspec/changes/archive/2026-12-16-fix-publication-closure-projection-call/),
code non attribué. L’ouverture et le scellement de la clôture utilisent le contrôle de projection
publié. Une projection divergente continue de suspendre la clôture.

[`resume-versioned-delivery-on-verified-projection`](openspec/changes/archive/2026-12-16-resume-versioned-delivery-on-verified-projection/),
code non attribué. Reprise d’une projection post-commit versionnée sur le même reçu
et conservation des préimages locales attestées. Le reçu historique 519 sert de référence.

[`resume-cab-cycle-on-verified-effects`](openspec/changes/archive/2026-12-16-resume-cab-cycle-on-verified-effects/),
code non attribué. Reprise des effets attestés des RUN Licences et Licence par
défaut, attente limitée aux ressources dépendantes et conservation des preuves
de qualification. Publication et activation suivent leurs reçus CAB.

[align-posix-project-settings-columns](openspec/changes/archive/2026-12-20-align-posix-project-settings-columns/), code non attribué. Répartition des réglages POSIX sur deux colonnes et retrait de deux textes.

[trigger-project-posix-reconciliation](openspec/changes/archive/2026-12-20-trigger-project-posix-reconciliation/), code non attribué. Réactualisation manuelle et créneau aléatoire quotidien pour les racines POSIX administrées.

[maintain-project-root-posix-permissions](openspec/changes/archive/2026-12-20-maintain-project-root-posix-permissions/), code non attribué. Administration des modes POSIX, veille et réconciliation quotidienne des racines explicitement configurées.

[qualify-amended-ted-web-candidate](openspec/changes/archive/2026-12-20-qualify-amended-ted-web-candidate/), code non attribué. Qualification du candidat amendé dans l’atelier avec le format de renouvellement existant.

[amend-unused-ted-web-preflight](openspec/changes/archive/2026-12-20-amend-unused-ted-web-preflight/), code non attribué. Amendement avant effet, à version égale, d’un prévol Web TED dans le cadrage existant. Incident CCAB-CAB-TED-PREFLIGHT-SCOPE-20261220-01.

[admit-refreshed-ted-preflight-candidate](openspec/changes/archive/2026-12-15-admit-refreshed-ted-preflight-candidate/), code non attribué. Admission du candidat renouvelé dans l’atelier avec montage en lecture seule et refus des chemins divergents.

[refresh-ted-preflight-after-host-update](openspec/changes/archive/2026-12-15-refresh-ted-preflight-after-host-update/), code non attribué. Le reçu CAB 2630 qualifie le rapprochement avec des fichiers locaux et le renouvellement du prévol Web inutilisé. La recette sur le RUN catalogue suit l’activation.

[reconcile-dirty-worktrees-before-verification](openspec/changes/archive/2026-12-09-reconcile-dirty-worktrees-before-verification/), code non attribué.
Correctif archivé le 9 décembre 2026 après la recette Git (CAB 2146) et OpenSpec strict (CAB 2147).
Publication et activation suivent leurs reçus CAB.

[`reconcile-clean-worktree-before-preflight`](openspec/changes/archive/2026-12-13-reconcile-clean-worktree-before-preflight/), code non attribué.
Le RUN peut rapprocher une base propre sur aperçu et autorisation avant le
prévol TED. La preuve sur le RUN initial suit l’activation du paquet.

## Concordance Git des worktrees qualifiés

[reconcile-qualified-git-worktree-baselines](openspec/changes/archive/2026-12-09-reconcile-qualified-git-worktree-baselines/), code non attribué. Reprise d’une publication Git sous NV après une avancée compatible de la branche. Les preuves de l’incident suivent les reçus CAB.

## Déploiement actif avant le report TED

[enforce-ted-live-host-first](openspec/changes/archive/2026-12-09-enforce-ted-live-host-first/), code non attribué.
Archivé le 9 décembre 2026. Le portail CAB actif a été contrôlé avant
report. Les reçus 2166 et 2167 valident la révision source.

[`enable-ted-active-web-deployments`](openspec/changes/archive/2026-12-11-enable-ted-active-web-deployments/), code non attribué.
L’adaptateur Web couvre la construction, l’activation atomique et la recette
sur le consommateur actif. OpenSpec strict et les recettes du témoin CAB,
d’un service indépendant, de la dérive et des ressources privées sont
attestés par `STAGE-1115-12-openspec-ted-web` et `STAGE-1115-12-active-web`.
La publication CICDF et l’activation CABU suivent leurs reçus respectifs.

[`resolve-ted-active-web-adapters-from-verified-deployments`](openspec/changes/archive/2026-12-12-resolve-ted-active-web-adapters-from-verified-deployments/), code non attribué.
La résolution de l’adaptateur utilise l’installation et la livraison vérifiées
du même paquet. Sept essais en atelier et la validation stricte du canon sont
attestés par `STAGE-1135-11-ted-web-adapter` et
`STAGE-1135-11-openspec-strict`. La recette sur le portail actif suit CABU.

## Lot de modèles publics en TED

[extend-ted-public-template-assets](openspec/changes/archive/2026-12-15-extend-ted-public-template-assets/), code non attribué.
Étend le renouvellement du candidat d’un RUN et atteste le lot par le témoin
Web existant. La publication Debian et l’activation suivent leurs reçus CAB.

## Continuité du candidat TED

[complete-ted-candidate-continuity-and-report](openspec/changes/archive/2026-12-09-complete-ted-candidate-continuity-and-report/), code non attribué. Change moteur couvrant la traversée du lecteur commun, le report sous réservation et la requalification après mise à jour. La disponibilité sur l’hôte suit le reçu CABU.

## Résilience des RUNs et worktrees Git

[add-resilient-run-recovery-and-isolate-git-worktrees](openspec/changes/archive/2026-12-08-add-resilient-run-recovery-and-isolate-git-worktrees/), code non attribué. Recette PostgreSQL/Git et OpenSpec strict réussis le 8 décembre 2026. Cible CAB 4.0.0. Publication et activation suivent leurs reçus CAB.

## Conventions ACL des prompts OpenSpec

[align-openspec-prompts-with-acl](openspec/changes/archive/2026-12-08-align-openspec-prompts-with-acl/), code non attribué. Change archivé le 8 décembre 2026 après qualification des 33 révisions du catalogue CAB, du maintien des repères historiques et de la reprise documentaire RCF. Les reçus CAB attestent séparément le report TED et la publication Git.

## Qualification TED du runtime sans migration

[`allow-ted-runtime-without-postgresql-migration`](openspec/changes/archive/2026-12-15-allow-ted-runtime-without-postgresql-migration/), code non attribué. Ce change traite la bascule et la restauration sur le même schéma PostgreSQL. Son activation est un prérequis du RUN Export.

## Migration Electric et requalification de clôture

[fix-electric-migration-and-post-publication-evidence](openspec/changes/archive/2026-12-19-fix-electric-migration-and-post-publication-evidence/), code non attribué. Correctif commun des droits Electric et du contrôle en clôture.

## Reconstruction intégrale des relevés DEVOPS

[rebuild-project-devops-from-current-model](openspec/changes/archive/2026-12-19-rebuild-project-devops-from-current-model/), code non attribué. Génération neuve depuis le modèle général, sans reprise de texte ni sauvegarde.

## PostgreSQL déclaré dans les relevés DEVOPS

[declare-postgresql-devops-databases](openspec/changes/archive/2026-12-30-declare-postgresql-devops-databases/),
code non attribué. L’inventaire par base déclarée alimente le modèle général.
Les relevés et variables des projets suivent PROJECT_DB. La qualification TED
et la publication Git suivent les reçus du RUN.

## Titre Python et documents volumineux des projets

[fix-devops-python-heading-and-project-document-limit](openspec/changes/archive/2026-12-19-fix-devops-python-heading-and-project-document-limit/), code non attribué. Reprise ciblée du relevé et lecture de deux documents jusqu’à 2 Mio.

## Navigation et hiérarchie des modèles par projet

[fix-project-template-navigation-and-devops-structure](openspec/changes/archive/2026-12-19-fix-project-template-navigation-and-devops-structure/), code non attribué. Fiches dédiées et reprise des relevés DEVOPS existants.

## Accès directs des fiches et clôture TED

[restore-project-template-links-and-ted-closure](openspec/changes/archive/2026-12-21-restore-project-template-links-and-ted-closure/), code non attribué. Routage des fiches projet et reconnaissance du report TED dans la clôture du RUN déjà publié.

## Édition des documents du catalogue projet

[edit-project-starter-templates](openspec/changes/archive/2026-12-21-edit-project-starter-templates/), code non attribué. Édition administrateur de quatre documents locaux. Recette sur 11 projets avant le report TED.

## Personnalisation des modèles par projet

[allow-project-template-customization](openspec/changes/archive/2026-12-20-allow-project-template-customization/), code non attribué. Synchronisation facultative d’AGENTS.md et de .gitignore, édition locale et confirmation du remplacement divergent. CAB 3164 à 3169 documentent les contrôles de la révision TED et du report.

## Catalogue vivant des modèles par projet

[add-live-project-template-catalog](openspec/changes/archive/2026-12-19-add-live-project-template-catalog/), code non attribué. Catalogue local actualisé via PostgreSQL et Electric, synchronisation des documents et régénération DEVOPS.

## Relevés DEVOPS 0.9

[refine-devops-inventory-and-project-defaults](openspec/changes/archive/2026-12-19-refine-devops-inventory-and-project-defaults/), code non attribué. Relevés 0.9, provenance du modèle et paramètres de bancs.

## Navigation Modèles

[standardize-page-headings](openspec/changes/archive/2026-12-23-standardize-page-headings/), code non attribué. Typographie des titres, écart sous le menu et en-tête du catalogue Modèles. Le candidat a été contrôlé dans Chromium et Firefox à 390 et 1 440 px. OpenSpec strict est réussi. La publication Git à version constante suit son reçu CAB.

[wrap-interface-tabs](openspec/changes/archive/2026-12-21-wrap-interface-tabs/), code non attribué. Retour à la ligne des onglets du lecteur et de la navigation. La fiche `.gitignore` a été validée sur le portail actif CAB 4.27.11. Chromium a contrôlé la disposition de quatre familles de barres avec la feuille CSS servie par le portail. Change archivé le 21 décembre 2026 après validation OpenSpec stricte (reçu CAB 3207). La publication suit le reçu Git.

[fix-devops-regeneration-feedback](openspec/changes/archive/2026-12-18-fix-devops-regeneration-feedback/), code non attribué. Confirmation et actualisation du hash en arrière-plan qualifiées dans Chromium. Publication et activation suivent leurs reçus CAB.

[complete-project-template-catalog](openspec/changes/archive/2026-12-18-complete-project-template-catalog/), code non attribué. Catalogue exhaustif, relevé DEVOPS.md issu des collecteurs DIU et copie vers les projets. Change archivé après qualification OpenSpec, Python, PostgreSQL, Chromium et Firefox. La publication et l’activation suivent leurs preuves propres.

[add-project-template-catalog](openspec/changes/archive/2026-12-15-add-project-template-catalog/), code non attribué. Tableau des huit modèles, deux overviews et projection PostgreSQL diffusée par Electric. Le développeur a confirmé sa recette sur le portail actif.

[edit-distributed-project-templates](openspec/changes/archive/2026-12-06-edit-distributed-project-templates/), code non attribué. Les recettes du 6 décembre 2026 qualifient les droits et la persistance des quatre modèles, le refus d’une révision concurrente et l’édition des sections et du document intégral sur Chromium et Firefox. La publication Git et l’activation suivent leurs preuves propres.

[show-template-section-headings](openspec/changes/archive/2026-12-03-show-template-section-headings/), code non attribué. Change archivé le 3 décembre 2026 après qualification des titres source dans le lecteur des quatre modèles, sur Chromium et Firefox. La publication et l’activation suivent les reçus CAB.

[add-template-navigation](openspec/changes/archive/2026-12-03-add-template-navigation/), code non attribué. Les vérifications du 3 décembre 2026 couvrent les huit fiches, le lecteur des quatre modèles embarqués, Chromium, Firefox et les routes Django. La publication et l’activation suivent les reçus CAB.

## Navigation DevOps

[move-apt-package-registration-to-overview](openspec/changes/archive/2026-12-29-move-apt-package-registration-to-overview/), code non attribué. L’ajout et la vérification des paquets APT se font dans un Overview ouvert depuis la barre du catalogue. OpenSpec strict, TypeScript/Vite, Chromium et Firefox à 390 et 1440 px, ainsi que le report TED ont été vérifiés. La publication Git à version constante suit son reçu CAB.

[allow-read-only-cab-instance-overview](openspec/changes/archive/2026-12-29-allow-read-only-cab-instance-overview/), code non attribué. Overview de cab en lecture seule. Chromium et Firefox à 390 et 1440 px, OpenSpec strict, TypeScript et report du portail actif attestés. Publication Git suivie par CAB.

[qualify-git-merged-sources-after-ted](openspec/changes/archive/2026-12-30-qualify-git-merged-sources-after-ted/), code non attribué. Preuve Git distincte par chemin fusionné après report TED. Treize tests ciblés et OpenSpec strict vérifiés. Livraison et activation suivent leurs reçus CAB.

[requalify-git-sources-after-reported-ted](openspec/changes/archive/2026-12-30-requalify-git-sources-after-reported-ted/), code non attribué. Requalification en atelier Git après rapprochement d’index et report TED attesté. Neuf tests ciblés et OpenSpec strict vérifiés. Livraison et activation suivent leurs reçus CAB.

[recover-git-contract-from-reported-ted](openspec/changes/archive/2026-12-29-recover-git-contract-from-reported-ted/), code non attribué. Reprise d’un contrat Git seul avant publication à partir du report TED et des sources attestés. Six contrôles ciblés et OpenSpec strict vérifiés. Livraison et activation suivent leurs reçus CAB.

[reopen-ted-from-proven-report-base](openspec/changes/archive/2026-12-29-reopen-ted-from-proven-report-base/),
code non attribué. Reprise d’un report TED dont la base du paquet correspond
aux bases Git attestées au report et à la reprise. Les 10 tests TED et OpenSpec
strict ont réussi. L’activation du correctif et la reprise du RUN déclarant
gardent leurs preuves propres.

[manage-devops-database-ownership](openspec/changes/archive/2026-12-30-manage-devops-database-ownership/),
code non attribué. Propriété du rôle dédié, transfert et drapeaux de la
fiche PostgreSQL, suppression des bases ordinaires et restitution des motifs
de protection. OpenSpec strict, seize tests PostgreSQL, Chromium, Firefox
et TypeScript vérifiés, puis Web et runtime TED attestés et reportés.

[create-devops-instance-database](openspec/changes/archive/2026-12-30-create-devops-instance-database/),
code non attribué. Création d’une base et d’un rôle dédié depuis la fiche
d’instance, avec inventaire DevOps et cascade de régénération des relevés.
OpenSpec strict, seize tests PostgreSQL, Chromium, Firefox et TypeScript
vérifiés, puis Web et runtime TED actifs attestés et reportés.

[fix-devops-database-table-actions-and-users](openspec/changes/archive/2026-12-29-fix-devops-database-table-actions-and-users/),
code non attribué. Édition des droits par base et affichage des utilisateurs titulaires
d’ACL propres à la base. Protection de la suppression des modèles et des accès du
compte CAB. OpenSpec strict, 13 tests PostgreSQL, Chromium et Firefox à 390 et 1440 px,
puis révision active vérifiée et report TED attestés. La publication Git à version
constante suit son reçu CAB.

[manage-devops-database-table](openspec/changes/archive/2026-12-29-manage-devops-database-table/),
code non attribué. Tableau des bases par instance, drapeau Devops et suppression
confirmée avec protection des bases de maintenance et de CAB. Chromium, Firefox,
onze tests PostgreSQL, TypeScript, OpenSpec strict et report TED attestés.
La publication Git à version constante suit son reçu CAB.

[polish-devops-database-instance-cards](openspec/changes/archive/2026-12-29-polish-devops-database-instance-cards/), code non attribué. Présentation du bloc cab vérifiée sous Chromium et Firefox à 390 et 1440 px. OpenSpec strict, TypeScript et report du portail actif attestés. Publication Git suivie par CAB.

[fix-devops-database-instance-navigation-and-protection](openspec/changes/archive/2026-12-28-fix-devops-database-instance-navigation-and-protection/), code non attribué. Navigation par nom et protection du cluster de CAB. Chromium et Firefox, 33 tests PostgreSQL, OpenSpec strict et report TED attestés. La publication Git suit son reçu CAB.

[manage-devops-postgresql-instance-lifecycle](openspec/changes/archive/2026-12-31-manage-devops-postgresql-instance-lifecycle/), code non attribué. Cycle systemd par cluster, création nommée via APT et édition de la provenance avec protection de la majeure CAB. Les preuves navigateur, moteur et TED suivent leurs reçus.

[manage-devops-database-instances](openspec/changes/archive/2026-12-28-manage-devops-database-instances/), code non attribué. Vues Instances et Base de données, métadonnées des clusters PostgreSQL, réglages d’écoute protégés et édition des droits et rôles. OpenSpec strict, 32 tests PostgreSQL et APT, Chromium et Firefox à 390 et 1 440 px et report TED attestés. La publication Git à version constante suit son reçu CAB.

[align-apt-title-to-tabs-spacing](openspec/changes/archive/2026-12-23-align-apt-title-to-tabs-spacing/), code non attribué.
La qualification Chromium en atelier mesure le même écart sous le titre des
trois catalogues à 390 et 1 440 px et vérifie la navigation clavier APT.
La publication Git à version constante suit son reçu CAB.

[add-devops-package-summary-actions](openspec/changes/archive/2026-12-23-add-devops-package-summary-actions/), code non attribué. Change archivé. Le RUN SCM-DEVOPS-PACKAGE-SUMMARY-ACTIONS-20261223 qualifie les actions des trois blocs à 390 et 1440 pixels dans Chromium et Firefox. La publication Git suit son reçu CAB.

[select-apt-repositories-by-debian-release](openspec/changes/archive/2026-12-27-select-apt-repositories-by-debian-release/), code non attribué. Dépôts prédéfinis et tableau APT sélectionnés selon Debian Trixie ou Forky. OpenSpec strict, 19 tests APT sur PostgreSQL isolé, index signés et report TED vérifiés. La publication Git suit son reçu CAB.

[fix-apt-repository-name-column-width](openspec/changes/archive/2026-12-27-fix-apt-repository-name-column-width/), code non attribué. Largeur stable de Nom du dépôt, Microsoft sur une ligne et Suite ajustée à sa valeur la plus large. Recette Chromium et Firefox et report TED attestés sur le premier RUN repris. La publication Git suit son reçu CAB.

[refine-devops-package-table-status](openspec/changes/archive/2026-12-27-refine-devops-package-table-status/), code non attribué. Colonnes Suite et État des dépôts APT, clé GPG entière, URL tronquée et pictogrammes des catalogues. OpenSpec strict, Chromium, Firefox, TypeScript et report TED vérifiés. La publication Git suit son reçu CAB.

[move-flatpak-engine-switch-after-update](openspec/changes/archive/2026-12-28-move-flatpak-engine-switch-after-update/), code non attribué. Interrupteur 0/1 après Mettre à jour, à droite de la barre d’actions Flatpak. Chromium et Firefox à 390 et 1 440 px et report TED attestés. La publication Git suit son reçu CAB.

[add-flatpak-engine-switch-to-catalogue](openspec/changes/archive/2026-12-27-add-flatpak-engine-switch-to-catalogue/), code non attribué. Bascule 0/1 après Actualiser dans le catalogue Flatpak, état hôte et confirmation partagés avec le bloc Paquets. Chromium et Firefox à 390 et 1 440 px et report TED attestés. La publication Git suit son reçu CAB.

[manage-flatpak-engine-and-system-remotes](openspec/changes/archive/2026-12-27-manage-flatpak-engine-and-system-remotes/), code non attribué. État observé du moteur Flatpak, activation APT et Flathub système, retrait sans purge et dépôts multiples. Validation du portail actif par TED, 40 tests sur PostgreSQL isolé et scénario Chromium et Firefox. La publication Git suit son reçu CAB.

[fix-devops-package-update-tooltip](openspec/changes/archive/2026-12-23-fix-devops-package-update-tooltip/), code non attribué. Change archivé. Correctif du pictogramme partagé dans la colonne État d’APT, Github et Flatpak. OpenSpec strict, TypeScript/Vite et six scénarios Chromium et Firefox réussis. Publication Git à version constante selon les reçus CAB.

[manage-devops-package-updates](openspec/changes/archive/2026-12-23-manage-devops-package-updates/), code non attribué. Change archivé. Périmètre validé le 23 décembre 2026 pour les actualisations APT, Github et Flatpak, les opérations groupées et l’Overview du bandeau. OpenSpec strict, 25 tests moteurs et six scénarios Chromium réussis. Portail et runtime qualifiés et report TED reçu en 4.28.6. Publication Git en attente de son reçu.

[edit-devops-package-metadata-and-home](openspec/changes/archive/2026-12-23-edit-devops-package-metadata-and-home/), code non attribué. Change archivé. Navigation Maison et édition APT, Github et Flatpak qualifiées sur CAB 4.28.3 après report TED. Publication Git à version constante selon les reçus CAB.

[allow-flatpak-catalog-registration](openspec/changes/archive/2026-12-22-allow-flatpak-catalog-registration/), code non attribué. L’ajout d’une application Flathub au catalogue remplace l’inventaire système dans la page Flatpak. Moteur et formulaire qualifiés par le RUN `SCM-FLATPAK-CATALOG-REGISTRATION-20261222`, avec contrôle Chromium du portail actif. Publication Git à version constante.

[align-devops-package-pages-with-cab](openspec/changes/archive/2026-12-22-align-devops-package-pages-with-cab/), code non attribué. Les cinq titres suivent Incidents, les onglets et clés APT ainsi que les blocs et états des moteurs sont alignés. Portail actif vérifié à 390 et 1 440 px dans le RUN `SCM-DEVOPS-PACKAGE-PAGES-20261222`. Publication Git à version constante.

[manage-apt-packages-and-repositories-from-devops](openspec/changes/archive/2026-12-22-manage-apt-packages-and-repositories-from-devops/), code non attribué. Catalogue APT, Codex, dépôts et cycle des paquets liés. Le RUN `SCM-DEVOPS-APT-PACKAGES-20261222` qualifie le moteur APT et PostgreSQL en atelier, ainsi que Chromium et Firefox. La livraison et l’activation suivent les reçus CAB.

[install-and-manage-dive-from-devops-docker](openspec/changes/archive/2027-01-02-install-and-manage-dive-from-devops-docker/), code non attribué. Installation initiale de Dive via le .deb GitHub contrôlé et APT, observation de l’hôte et opérations dans Éditer Docker, nettoyage des téléchargements GitHub sous /tmp.

[adopt-local-compose-and-dive](openspec/changes/archive/2027-01-02-adopt-local-compose-and-dive/), code non attribué. Reprise confirmée des copies locales Compose et Dive, protection des chemins, gestion APT de Dive installé par paquet et ordre des lignes Docker.

[align-devops-docker-card-width](openspec/changes/archive/2027-01-02-align-devops-docker-card-width/), code non attribué. Grille Projet partagée et gouttière stable. Parité exacte Docker / Configuration observée sur le portail CAB aux fenêtres de 390, 1 280 et 1 440 px. Reçus TED 4061 et 4062.

[align-devops-docker-card-with-projects](openspec/changes/archive/2027-01-01-align-devops-docker-card-with-projects/), code non attribué. Typographie des blocs Projet, logo Docker et retrait du reçu moteur terminé de la carte. Portail TED et recettes Chromium/Firefox qualifiés.

[manage-devops-docker-engine](openspec/changes/archive/2027-01-01-manage-devops-docker-engine/), code non attribué. Inventaire Docker et NVIDIA, gestion APT et GitHub, configuration du daemon. Le RUN `SCM-DEVOPS-DOCKER-ENGINE-20270101` atteste le report TED de la page active et les reçus 4038 à 4040. La publication suit les reçus du RUN.

[register-container-tools-in-devops-catalogues](openspec/changes/archive/2026-12-31-register-container-tools-in-devops-catalogues/), code non attribué. Entrées APT Docker et NVIDIA, lien Debian uidmap, entrées GitHub Dive et Docker Compose. Contrôles OpenSpec et Catalogue réussis. Les neuf fiches sont vérifiées sous TED 4.31.12, notamment la candidate NVIDIA.

[manage-flatpak-packages-from-devops](openspec/changes/archive/2026-12-22-manage-flatpak-packages-from-devops/), code non attribué. Catalogue, moteur et tableau Flatpak autonomes pour NotepadNext et Postman. PostgreSQL isolé, Chromium et Firefox vérifiés par le RUN `SCM-DEVOPS-FLATPAK-PACKAGES-20261222`. Publication Git à version constante selon les reçus CAB.

[move-devops-package-summary-to-packages](openspec/changes/archive/2026-12-22-move-devops-package-summary-to-packages/), code non attribué. Le bloc hôte reste sur Système et les synthèses APT, GitHub et Flatpak rejoignent l’accueil Paquets. Les preuves de qualification et de publication suivent les reçus du RUN `SCM-CAB-DEVOPS-PACKAGE-SUMMARY-20261222`.

[add-devops-system-overview](openspec/changes/archive/2026-12-22-add-devops-system-overview/), code non attribué. Accueil Système avec identité de l’hôte CAB, synthèse des trois moteurs de paquets et navigation Paquets. Les qualifications suivent les reçus du RUN `SCM-CAB-DEVOPS-SYSTEM-OVERVIEW-20261222`.

[refresh-devops-github-package-metadata](openspec/changes/archive/2026-12-22-refresh-devops-github-package-metadata/), code non attribué. Actualisation manuelle du paquet dans Actions et recherche de la dernière version compatible. Recette PostgreSQL, Chromium et Firefox exécutée en atelier avec des réponses Github contrôlées. La publication et l’activation suivent les reçus CAB.

[manage-github-packages-from-devops](openspec/changes/archive/2026-12-22-manage-github-packages-from-devops/), code non attribué. Registre PostgreSQL et moteur CAB indépendant, tableau et parcours confirmés. Requalification TED sur CAB 4.27.14. Codex CLI et OpenCode 2.x sont observés en ligne par la requête directe, avec repli générique sur les tags. Les deux relevés sont persistés sur le portail actif.

[add-devops-system-inventory](openspec/changes/archive/2026-12-21-add-devops-system-inventory/), code non attribué. Menu Système et onglets Paquet, relevés PostgreSQL et diagnostic d’indisponibilité. Le RUN déclarant a repris l’opération TED sur CAB 4.27.12. La qualification Web et PostgreSQL est attestée. La collecte Github locale reste indisponible avec le préfixe de version OpenCode observé.

[add-devops-navigation](openspec/changes/archive/2026-12-02-add-devops-navigation/), code non attribué.
La qualification du 2 décembre 2026 couvre la barre principale, la disposition Projets, les rubriques et les sous-pages Langages dans Chromium et Firefox. La publication et l’activation suivent les reçus CAB.

## Retrait d’une archive OpenSpec

Le change `verify-archive-retirement-at-cleanup` intègre le retrait au
Nettoyage, relit la couverture des tâches réparties entre remplacements et
sérialise l’admission SGS avec le retrait. Le reçu historique Export relève
de la reprise après activation.

[retire-openspec-archive-and-refresh-statistics](openspec/changes/archive/2026-12-01-retire-openspec-archive-and-refresh-statistics/), code non attribué.
Le retrait autorisé et le recalcul SGS sont qualifiés par sept scénarios PostgreSQL le 1 décembre 2026. La publication et l’activation suivent les reçus CAB.

## Corbeille de la carte Configuration

[align-project-configuration-trash-icon](openspec/changes/archive/2026-12-01-align-project-configuration-trash-icon/), code non attribué.
Le change reprend les tâches et preuves de la suppression de projet, puis aligne la corbeille sur le stylo. Chromium et Firefox ont vérifié le rendu et le parcours le 1 décembre 2026. L’ancienne archive reste référencée pour sa contribution SGS.

## Suppression de projet

[allow-full-project-deletion-with-stopped-sgs](openspec/changes/archive/2026-12-04-allow-full-project-deletion-with-stopped-sgs/),
code non attribué. Le 4 décembre 2026, cinq contrôles PostgreSQL ont couvert
la suppression complète malgré un job SGS arrêté limité au rapport global,
la purge seule, le processus actif, les effets supplémentaires et l’admission
d’un job pendant la suppression. La publication Git suit le reçu CAB.

[delete-project-from-configuration](openspec/changes/archive/2026-12-01-delete-project-from-configuration/),
code non attribué. Les contrôles CAB du 1 décembre 2026 couvrent la double
confirmation dans Chromium et Firefox, la purge PostgreSQL et les deux
options de dossier. Publication et activation suivies par CICDF et CABU.

## Écoute réseau de CAB

[configure-platform-network-listener](openspec/changes/archive/2026-12-01-configure-platform-network-listener/),
code non attribué, complète le socle système. Les contrôles du 1 décembre
2026 dans le RUN CAB-NETWORK-LISTENER-20261201 couvrent TCP 8790 en IPv4/IPv6,
la configuration persistante, le redémarrage, la restriction d’adresse et
le formulaire dans Chromium et Firefox. La publication et l’activation
sont suivies sur leurs reçus CICDF et CABU.

## Compteurs d’entrée du cycle

`fix-codex-uncached-input-display`, code non attribué. Les vues du cycle
présentent dans `Te` l’entrée non relue dans le cache pour Codex. PostgreSQL,
Chromium et Firefox ont vérifié le calcul et son affichage le 30 novembre 2026.
La publication et l’activation sont établies par leurs reçus CAB.

## Charge CPU du service

`reduce-cab-background-cpu`, code non attribué. Les veilles de métadonnées et
de tâches, la télémétrie Codex, les clôtures historiques et la convergence
MCP sont qualifiées au sein du même RUN. La comparaison sur l'hôte distingue
le service, Electric, les connexions PostgreSQL CAB et les connecteurs.

## Réconciliation des admissions de publication

[reconcile-superseded-statistics-index-job](openspec/changes/archive/2026-12-18-reconcile-superseded-statistics-index-job/proposal.md), code non attribué. Le correctif HVP1 couvre le verrou statistique ancien qui bloque la clôture malgré une livraison ultérieure attestée.

[resume-cicdf-release-after-native-postcommit-recovery](openspec/changes/archive/2026-12-17-resume-cicdf-release-after-native-postcommit-recovery/proposal.md), code non attribué. Le RUN correctif HVP1 prolonge la reprise de release après un jalon automatique sur les reçus passés par une reprise postcommit native. La validation du déclarant reste distincte.

[resume-cicdf-release-after-automatic-project-state](openspec/changes/archive/2026-12-17-resume-cicdf-release-after-automatic-project-state/proposal.md), code non attribué. Le RUN correctif HVP1 du 17 décembre 2026 qualifie la reprise d’une release arrêtée avant émission après l’initialisation automatique du jalon projet. Les trois scénarios isolés et les tests ciblés sont contrôlés par le reçu CAB `STAGE-1204-10-reprise-release-hvp1`. La livraison et l’activation relèvent de leurs reçus.

[prevent-stage-check-deadlocks](openspec/changes/archive/2026-11-29-prevent-stage-check-deadlocks/), code non attribué. La recette PostgreSQL du 29 novembre 2026 vérifie la compatibilité des verrous de projection avec les clés étrangères, la conservation des résultats de tests et la réconciliation administrative de contrôles arrêtés par une précédente session du noyau.

[automate-publication-recovery-and-cabu](openspec/changes/archive/2026-11-26-automate-publication-recovery-and-cabu/),
code non attribué. La qualification PostgreSQL du 26 novembre 2026 couvre la
compatibilité des verrous MCP avec les clés étrangères, les reprises bornées
et la demande CABU liée au paquet attesté après clôture.

[recover-uncertain-publication-admission](openspec/changes/archive/2026-11-26-recover-uncertain-publication-admission/),
code non attribué. Le contrôle PostgreSQL du 26 novembre 2026 couvre
l’adoption du reçu et la reprise unique sur preuves. Chromium et Firefox
vérifient le pictogramme de l’état « Indéterminé » dans les douze onglets.

## Statistiques en fin de Clôture

[defer-statistics-to-run-closure](openspec/changes/archive/2026-11-25-defer-statistics-to-run-closure/),
code non attribué. Évolution du cycle Publication avec collecte finale, rapports
locaux en Clôture et prise en compte des rapports admissibles au commit de
publication suivant. La recette sur un nouveau RUN est prévue après activation.

## Déploiements TED avec migration

[support-ted-stateful-deployments](openspec/changes/archive/2026-12-13-support-ted-stateful-deployments/) traite la qualification mixte Web, runtime et schéma PostgreSQL. Le prévol et les vérifications de recette suivent les preuves CAB du change.

## Consultation des sessions archivées

[track-completed-run-stages](openspec/changes/archive/2026-12-10-track-completed-run-stages/), code non attribué. Décompte des étapes attestées, diffusion Electric et épinglage à l’archivage. Archivage OpenSpec le 10 décembre 2026 après la recette PostgreSQL, TypeScript, Vite et OpenSpec du reçu CAB 2187.

[count-validated-no-action-run-stages](openspec/changes/archive/2026-12-11-count-validated-no-action-run-stages/), code non attribué. Archive du 11 décembre 2026 après qualification du décompte, de la reprise PostgreSQL, du contrat OpenSpec et de la compilation Web. Livraison et activation suivent leurs reçus CAB.

[reconcile-run-stage-dispensations](openspec/changes/archive/2026-12-11-reconcile-run-stage-dispensations/), code non attribué. Archive du 11 décembre 2026 après qualification des dispenses finales et du profil, dont la reprise PostgreSQL sur les preuves des deux RUN Actions. Livraison et activation suivent leurs reçus CAB.

[pin-project-sessions](openspec/changes/archive/2026-12-09-pin-project-sessions/), code non attribué.
Épingles personnelles des sessions avec stockage PostgreSQL par RUN et flux
Electric filtré par compte. Recette de la révision réconciliée réussie le
9 décembre 2026 (reçus CAB 2156 et 2157). Publication selon son reçu Git.

[show-session-cycle-totals](openspec/changes/archive/2026-11-29-show-session-cycle-totals/),
code non attribué. Les tableaux des sessions affichent les totaux du Résumé
persistés par RUN et actualisés via Electric. PostgreSQL a vérifié les
totaux et leur mise à jour après archivage. Le rendu React a vérifié
l’ordre des colonnes et les valeurs affichées le 29 novembre 2026.

[remove-standalone-session-archive-pages](openspec/changes/archive/2026-11-25-remove-standalone-session-archive-pages/),
code non attribué. Les pages Sessions globales et par projet regroupent la
consultation des archives dans l’onglet Archivées. La recette de l’interface
contrôle les anciennes adresses, les deux onglets et le retour depuis un RUN remplacé.

## Tableaux des cycles de session

[adjust-cycle-summary-typography](openspec/changes/archive/2026-11-30-adjust-cycle-summary-typography/), code non attribué. La grille typographique du Résumé est vérifiée dans Chromium et Firefox aux largeurs Mobile, Tablette, HD et Full HD. Les deux tableaux restent à 12 px à 100 %.

[summarize-session-stage-iterations](openspec/changes/archive/2026-11-29-summarize-session-stage-iterations/), code non attribué. Les douze onglets d’étape affichent la durée et le coût cumulés. Le coût par passage est repris dans PostgreSQL et actualisé via Electric. PostgreSQL, Chromium et Firefox ont vérifié les données et l’interface le 29 novembre 2026.

[summarize-all-session-cycle-iterations](openspec/changes/archive/2026-11-29-summarize-all-session-cycle-iterations/), code non attribué. Le Résumé remonte le cumul des cycles dans son en-tête, cumule les passages par étape et affiche le coût total de chaque itération avant son état. Les contrôles du 29 novembre 2026 couvrent PostgreSQL, Chromium, Firefox et l’actualisation du Résumé via Electric.

[inline-last-stage-cycle-metrics](openspec/changes/archive/2026-11-29-inline-last-stage-cycle-metrics/), code non attribué. Durée, compteurs et coût de la dernière itération dans le Résumé, et coût dans les douze onglets d’étape. Les deux vues ont été contrôlées dans Chromium et Firefox le 29 novembre 2026.

[fix-stage-details-with-token-tracking](openspec/changes/archive/2026-11-28-fix-stage-details-with-token-tracking/), code non attribué. Rétablissement de la lecture des étapes avec suivi des tokens persisté.

[fix-cycle-and-stage-cost-totals](openspec/changes/archive/2026-11-28-fix-cycle-and-stage-cost-totals/), code non attribué. Périmètre des coûts du Résumé et cumul des coûts du bloc de chaque étape.

[consolidate-stage-token-telemetry](openspec/changes/archive/2026-11-28-consolidate-stage-token-telemetry/), code non attribué. Ouverture automatique de la mesure, rapprochement des relevés tardifs prouvés et suivi dans le Résumé et les étapes. La qualification et l’activation sont établies par les reçus CAB.

[update-session-cycle-summary-tables](openspec/changes/archive/2026-11-28-update-session-cycle-summary-tables/), code non attribué. Durée du total, titres, en-têtes et états du Résumé. Chromium et Firefox ont vérifié les libellés, les pictogrammes et les alignements le 28 novembre 2026.

[align-session-agent-model-columns](openspec/changes/archive/2026-11-28-align-session-agent-model-columns/), code non attribué. Le Résumé regroupe les périodes de même configuration par cycle et place Raisonnement et LLM avant les quatre tarifs alignés. Chromium et Firefox contrôlent les en-têtes et l’alignement du Résumé et des douze étapes le 28 novembre 2026.

[show-cycle-summary-costs-and-agents](openspec/changes/archive/2026-11-28-show-cycle-summary-costs-and-agents/), code non attribué. Coûts par catégorie et totaux du Résumé, coûts par itération et périodes des modèles. Agrégats vérifiés sur PostgreSQL et rendu contrôlé sur Chromium et Firefox le 28 novembre 2026.

[correct-cycle-token-accounting-and-stage-telemetry](openspec/changes/archive/2026-11-28-correct-cycle-token-accounting-and-stage-telemetry/), code non attribué. Bases tarifaires des compteurs Codex et OpenCode et contrôle de la télémétrie par rôle et tentative. Qualification PostgreSQL du 28 novembre 2026 et format des coûts vérifié sur Chromium et Firefox.

Le change `guard-stage-telemetry-and-action-time` couvre le diagnostic de télémétrie, ses relances, la durée des actions et la précision des coûts du cycle. La qualification et l’activation sont établies par les reçus CAB.

[show-stage-session-agents](openspec/changes/archive/2026-11-27-show-stage-session-agents/),
code non attribué. PostgreSQL, Chromium et Firefox vérifient les observations
dans `sessions_agents`, le catalogue et l’alignement du tableau Agents sous Cycle.

[align-stage-cycle-and-action-tables](openspec/changes/archive/2026-11-27-align-stage-cycle-and-action-tables/),
code non attribué. Chromium et Firefox vérifient les marges et la typographie
communes à Cycle et Actions, ainsi que les gabarits de tokens élargis.

[show-last-stage-cycle-costs](openspec/changes/archive/2026-11-27-show-last-stage-cycle-costs/),
code non attribué. Chromium et Firefox vérifient les deux groupes de colonnes
élargies, l’alignement du bloc et les coûts du dernier passage.

[widen-stage-cycle-columns](openspec/changes/archive/2026-11-26-widen-stage-cycle-columns/),
code non attribué. La recette Chromium et Firefox du 26 novembre 2026
vérifie les colonnes élargies et les unités h, m et s dans les douze onglets.

[summarize-last-cycle-per-stage](openspec/changes/archive/2026-11-26-summarize-last-cycle-per-stage/),
code non attribué. Les vérifications Chromium et Firefox du 26 novembre 2026
couvrent le dernier passage dans l’en-tête de chaque onglet, les gabarits,
les colonnes C sans données et le pictogramme « Non exécuté ».

[size-stage-cycle-columns](openspec/changes/archive/2026-11-26-size-stage-cycle-columns/),
code non attribué. Les contrôles Chromium et Firefox du 26 novembre 2026
vérifient les colonnes de tokens calibrées sur `999 M`, l’espacement, la
largeur extensible d’État et la coche verte « Terminé » dans les douze onglets.

[compact-stage-cycle-tables](openspec/changes/archive/2026-11-26-compact-stage-cycle-tables/),
code non attribué. La recette Chromium et Firefox du 26 novembre 2026 couvre
les douze onglets, les lignes compactes, les cumuls de tokens, les états « En
cours » et « Annulé » et le défilement limité au tableau sur mobile.

[show-all-cycle-table-rows](openspec/changes/archive/2026-11-24-show-all-cycle-table-rows/),
code non attribué. La recette du 24 novembre 2026 a qualifié le Résumé et les
étapes 1 à 12 sans pagination ni recherche, ainsi que le maintien des contrôles
sur l’accueil projet. Attribution ultérieure par ACL.

## Détail des sessions de codage

[remove-session-terminal-panel](openspec/changes/archive/2026-11-24-remove-session-terminal-panel/),
code non attribué. La recette CAB du 24 novembre 2026 a vérifié le détail
pleine largeur sans panneau Terminal dans Chromium et Firefox, sur ordinateur
et mobile. Attribution ultérieure par ACL.

## Fiche des changes OpenSpec

[add-project-change-detail](openspec/changes/archive/2026-11-24-add-project-change-detail/),
code non attribué. Fiche et icônes qualifiées sur Chromium et Firefox. Attribution ultérieure par ACL.

## Épinglage des changes OpenSpec

[pin-project-changes](openspec/changes/archive/2026-12-13-pin-project-changes/) ajoute des
épingles personnelles aux sources ouvertes et archivées du projet.
La qualification du portail actif et la publication suivent les reçus CAB.

## Catalogue OpenSpec des projets

[add-project-openspec-changes](openspec/changes/archive/2026-11-24-add-project-openspec-changes/),
code non attribué. Les recettes PostgreSQL, Electric, Chromium et Firefox
ont qualifié la page Changes et la synchronisation des sources OpenSpec.
La livraison et l’activation sont vérifiées sur les reçus CAB.

## Édition des clés API enregistrées

[edit-stored-agent-api-keys](openspec/changes/archive/2026-12-15-edit-stored-agent-api-keys/),
code non attribué. Consultation et remplacement d’une clé par un administrateur.
Le 15 décembre 2026, PostgreSQL isolé, Chromium et Firefox ont qualifié le change
dans les reçus CAB `STAGE-1173-11-api-key-data` et `STAGE-1173-11-api-key-web`.
La publication et l’activation sont suivies sur les reçus CICDF et CABU.

## Actualisation des clés et des catalogues fournisseurs

[refresh-provider-api-key-health](openspec/changes/archive/2026-11-23-refresh-provider-api-key-health/),
code non attribué. Le 23 novembre 2026, les contrôles sur PostgreSQL isolé,
Chromium et Firefox ont couvert les états, les actions et la projection
Electric simulée. Sur l’hôte, la clé OpenAI a donné accès aux quotas de
fine-tuning de huit modèles. L’archivage OpenSpec est effectué et les reçus
CICD et CABU portent ensuite la publication et l’activation.

## Centre de notifications

[uniform-notification-popup-and-clear-messages](openspec/changes/archive/2026-11-23-uniform-notification-popup-and-clear-messages/),
code non attribué. Ce change fixe la taille de la popup et ajoute la purge
globale des messages administrateur, avec maintien des questions et reçus.
Il s’appuie sur le centre de notifications du socle `system-platform`.
Le 23 novembre 2026, le test de persistance isolé et les contrôles Chromium
et Firefox ont réussi, ainsi que la compilation du frontend.

## Diagnostics des actions Git et de la publication Docker

[diagnose-project-forge-actions](openspec/changes/archive/2026-11-23-diagnose-project-forge-actions/),
code non attribué. Les Overviews détaillent les refus d’action Git et les
échecs de publication. Le 23 novembre 2026, les tests Python ont exercé le
refus atomique sur des dépôts temporaires. Chromium et Firefox ont vérifié
l’affichage d’un échec de rafraîchissement local et d’un reçu de publication.

## Construction Docker locale et diagnostic Fabrique

[fix-dockerfile-case-in-artifact-builds](openspec/changes/archive/2026-12-10-fix-dockerfile-case-in-artifact-builds/), code non attribué. Le 10 décembre 2026, les tests du constructeur ont vérifié le choix du fichier et les refus via la Fabrique et la CI/CD depuis Git, avec Docker simulé.

[decouple-docker-factory-and-diagnose-builds](openspec/changes/archive/2026-11-23-decouple-docker-factory-and-diagnose-builds/),
code non attribué. La Fabrique observe les images Docker indépendamment des
forges et ouvre l’Overview en cas de refus ou d’échec. Le 23 novembre 2026,
les contrôles Python, Chromium et Firefox vérifient les deux tags, la reprise
de l’image par le plan de publication et les diagnostics. Les échanges Docker
et forge sont simulés dans ce banc.

## Synchronisation bidirectionnelle des forges

[allow-fresh-forge-sync-after-divergence](openspec/changes/archive/2026-11-23-allow-fresh-forge-sync-after-divergence/), code non attribué.
L’Overview permet de choisir le dépôt source ou de clore une tentative
divergente avant un nouvel aperçu. Les tests Python, Chromium et Firefox
ont passé le 23 novembre 2026 sur les trois forges de test.

```mermaid
flowchart LR
    forgeResume["allow-fresh-forge-sync-after-divergence<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class forgeResume provisional
```

## Réconciliation des envois de forge

[reconcile-uncertain-forge-operations](openspec/changes/archive/2026-11-23-reconcile-uncertain-forge-operations/), code non attribué. L’Overview
propose une lecture de la branche et des tags attendus après une opération
incertaine. Qualification locale Python, Chromium et Firefox le 23 novembre
2026. La réconciliation préserve le reçu initial et n’effectue aucun envoi.

```mermaid
flowchart LR
    forgeReconcile["reconcile-uncertain-forge-operations<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class forgeReconcile provisional
```

## Politique TLS commune aux forges

[unify-cab-project-forge-tls](openspec/changes/archive/2026-11-23-unify-cab-project-forge-tls/), code non attribué. Les clients API et Git de CAB
acceptent tout certificat sur les forges configurées. L’éditeur retire le
réglage historique. Les tests Python, Chromium et Firefox ont passé le
23 novembre 2026 sur des cibles de test.

```mermaid
flowchart LR
    forgeTls["unify-cab-project-forge-tls<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class forgeTls provisional
```

## Diagnostic du rafraîchissement des forges

[diagnose-forge-repository-refresh](openspec/changes/archive/2026-11-23-diagnose-forge-repository-refresh/), code non attribué. La fenêtre de
l’Overview affiche les étapes de la tentative manuelle qui a échoué.
Le rafraîchissement GitLab applique son réglage TLS. Contrôles locaux
Python, Chromium et Firefox réussis le 23 novembre 2026.

```mermaid
flowchart LR
    forgeRefresh["diagnose-forge-repository-refresh<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class forgeRefresh provisional
```

## Politique TLS de l’authentification Forgejo

[honor-forgejo-auth-tls-policy](openspec/changes/archive/2026-11-23-honor-forgejo-auth-tls-policy/), code non attribué.
Le profil et la vérification du dépôt Forgejo acceptent tout certificat par
HTTPS. Les tests ciblés du 23 novembre 2026 couvrent aussi les politiques
GitLab et GitHub, la console et le résultat mémorisé.

```mermaid
flowchart LR
    forgejoTls["honor-forgejo-auth-tls-policy<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class forgejoTls provisional
```

## Politique TLS de l’authentification GitLab

[honor-gitlab-auth-tls-policy](openspec/changes/archive/2026-11-23-honor-gitlab-auth-tls-policy/), code non attribué.
Le réglage existant s’applique au profil et au dépôt. Les tests locaux du
23 novembre 2026 couvrent les modes TLS et l’invalidation du cache.

```mermaid
flowchart LR
    gitlabTls["honor-gitlab-auth-tls-policy<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class gitlabTls provisional
```

## Diagnostic d’authentification des forges

[diagnose-forge-auth-transport](openspec/changes/archive/2026-11-23-diagnose-forge-auth-transport/),
code non attribué. Diagnostic DNS, TCP, TLS et HTTP pour le profil et le dépôt
de GitLab, GitHub et Forgejo. Six tests qualifiés le 23 novembre 2026 par CAB
sur le reçu `STAGE-894-8-forge-auth`. La sonde GitLab expire avant TLS.

```mermaid
flowchart LR
    forgeAuth["diagnose-forge-auth-transport<br/>code non attribué — archivé"]
    classDef provisional stroke-dasharray: 4 4
    class forgeAuth provisional
```

## Synchronisation des catalogues des agents

[synchronize-agent-catalogs-live](openspec/changes/archive/2026-11-23-synchronize-agent-catalogs-live/),
code non attribué. Projection Electric, vérification SHA-256 avant recalcul,
fichiers consultables et administration de la complétion. Vérifications du
23 novembre 2026 sur Chromium, Firefox et PostgreSQL isolé, reçus
`STAGE-893-7-agent-live-web` et `STAGE-893-7-agent-live-data`. Le serveur
Electric isolé a reçu l’instantané PostgreSQL puis une modification WAL sur le
même flux.

## Alignement des contrôles du catalogue

[align-model-policy-editor-fields](openspec/changes/archive/2026-11-23-align-model-policy-editor-fields/),
code non attribué. Recherche après Dernier dans les trois tableaux, libellé
du filtre et placement des sélecteurs de Triage. Vérifications du
23 novembre 2026 sur Chromium et Firefox, reçu `STAGE-892-7-editor-fields-web`.

## Sélecteur de fournisseurs des politiques

[correct-model-policy-provider-picker](openspec/changes/archive/2026-11-23-correct-model-policy-provider-picker/),
code non attribué. Champ ouvrant distinct et inclusion de tous les fournisseurs
sans sélection. Vérifications du 23 novembre 2026 sur Chromium, Firefox et
PostgreSQL isolé, reçus `STAGE-891-7-provider-picker-web` et
`STAGE-891-7-provider-picker-data`.

## Filtre de fournisseurs des politiques de modèles

[filter-model-policy-providers](openspec/changes/archive/2026-11-22-filter-model-policy-providers/),
code non attribué. Sélection multiple des fournisseurs et ajustements de
l’Overview. Vérifications du 22 novembre 2026 sur Chromium, Firefox et
PostgreSQL isolé, reçus `STAGE-890-7-policy-providers-web` et
`STAGE-890-7-policy-providers-data`.

## Tri des politiques de modèles

[configure-model-policy-sort](openspec/changes/archive/2026-11-22-configure-model-policy-sort/),
code non attribué. Tri tarifaire enregistré, numérotation des résultats des
politiques et Overview élargi. Vérifications du 22 novembre 2026 dans CAB
sur Chromium, Firefox et PostgreSQL isolé, reçus `STAGE-889-7-model-sort-web`
et `STAGE-889-7-model-sort-data`.

## Message du premier commit

[default-initial-project-commit-message](openspec/changes/archive/2026-11-23-default-initial-project-commit-message/),
code non attribué. Le formulaire et le serveur utilisent « Initialisation du projet »
par défaut pour le premier commit. Vérifications du 23 novembre 2026 avec 13 tests
Git, TypeScript et les trois états du formulaire dans Chromium et Firefox.
La publication et l’activation sont suivies sur les reçus CICDF et CABU.

## Correctif des contrôles de politique

[correct-model-policy-controls](openspec/changes/archive/2026-11-22-correct-model-policy-controls/),
code non attribué. Actions après Dernier, exclusion par nom et quatre bornes
de cache. Vérifications du 22 novembre 2026 sur Chromium, Firefox et PostgreSQL
isolé, reçus `STAGE-888-7-policy-controls-web` et `STAGE-888-7-policy-controls-data`.

## Politiques du catalogue de modèles

[filter-agent-model-catalogs](openspec/changes/archive/2026-11-22-filter-agent-model-catalogs/),
code non attribué. Tableaux paginés, suppression protégée des fournisseurs,
tarifs de cache et politiques de modèles persistantes. Vérifications CAB
du 22 novembre 2026 sur PostgreSQL, Chromium et Firefox, reçus
`STAGE-887-7-catalog-rules` et `STAGE-887-7-catalog-web`.
La publication et l’activation sont suivies sur les reçus CICDF et CABU.

## Catalogue des agents et des fournisseurs

[manage-agent-provider-catalogs](openspec/changes/archive/2026-11-22-manage-agent-provider-catalogs/),
code non attribué. Rappels sous Administration → Agents, clés chiffrées au TPM,
catalogues PostgreSQL et enrichissement quotidien par models.dev. Vérifications CAB
du 22 novembre 2026 sur Chromium, Firefox et PostgreSQL isolé, reçus
`STAGE-886-11-agent-catalog-web` et `STAGE-886-11-agent-catalog-data`.
La publication et l’activation sont suivies sur les reçus CICDF et CABU.

## Réservations de ressources

[Reprise du bail avec un lot ajustable](openspec/specs/resource-reservations/spec.md).
Le propriétaire peut redemander les mêmes fichiers ou soumettre un lot
révisé dans la même étape du même RUN. CAB vérifie le contexte Git et les
autorisations avant d’ouvrir la nouvelle tentative.

[`recover-stage-writes-after-reservation-expiry`](openspec/changes/archive/2026-12-07-recover-stage-writes-after-reservation-expiry/),
code non attribué. La recette PostgreSQL du 7 décembre 2026 vérifie la
reprise de l’implémentation au même RUN après expiration, la conservation de
l’ancien reçu et les refus sur fichier divergent, bail étranger et effet inconnu.

[`resume-blocked-runs-after-delivered-recovery`](openspec/changes/archive/2026-12-07-resume-blocked-runs-after-delivered-recovery/),
code non attribué. La recette PostgreSQL fait reprendre le RUN d’origine à
6/12, vérifie ses propres contrôles et clôture à 12/12 à partir d’une
livraison liée dont le reçu n’est utilisé qu’à Publication.

[`scope-resource-reservations-to-stage-attempts`](openspec/changes/archive/2026-12-05-scope-resource-reservations-to-stage-attempts/),
code non attribué. Lot d’une tentative acquis à l’entrée, lecture sans
réservation et restitution silencieuse aux passages et à la clôture. Les
preuves d’effet et les profils historiques restent protégés.

[unify-resource-reservations](openspec/changes/archive/2026-11-22-unify-resource-reservations/),
code non attribué. Table PostgreSQL des baux, échéances et notifications,
restitution protégée et page Electric. La qualification locale du 22 novembre 2026 couvre PostgreSQL éphémère,
TypeScript/Vite et Chromium/Firefox avec un flux Electric simulé. La
publication et l’activation sont suivies sur les reçus CICDF et CABU.

## Tokens du cycle de session

[measure-session-cycle-tokens](openspec/changes/archive/2026-11-22-measure-session-cycle-tokens/), code non attribué. Mesures de tokens PostgreSQL par rôle et par action, étape et cycle, cumuls de session et de change actualisés via Electric. Les mandats autorisés peuvent être complétés pendant un RUN avec un reçu distinct. Contrôles locaux le 22 novembre 2026 sur PostgreSQL, Chromium et Firefox. Livraison et activation sont vérifiables sur les reçus CICDF et CABU.

## Synthèse des itérations de session

[summarize-session-cycle-iterations](openspec/changes/archive/2026-11-22-summarize-session-cycle-iterations/), code non attribué. Synthèse PostgreSQL/Electric des cycles du RUN, Informations réordonnées, distinction cumul/dernier cycle et durée des actions des douze étapes. Validation native le 22 novembre 2026 : 31 tests PostgreSQL, 3 contrôles de formatage, TypeScript/Vite et Chromium/Firefox avec actualisation Electric sans navigation. Sources : tâches du change et reçus STAGE-878-8-cycles / STAGE-878-8-web. Livraison CICDF et activation CABU à vérifier séparément.

## Bloc Session et détails du cycle

[correct-session-block-layout](openspec/changes/archive/2026-11-22-correct-session-block-layout/), code non attribué. Change archivé le 22 novembre 2026. TypeScript, compilation Vite, navigation et affichage vérifiés sur Chromium et Firefox. Livraison et activation à vérifier sur les reçus CAB.

## Tableau des incidents CCAB — 19 novembre 2026

`show-project-ccab-incidents-table`, code non attribué : tableau paginé par projet,
consultation structurée en lecture seule et déclaration JSON complète.
Validation directe sur l’hôte : huit déclarations conservées après renommage en
`ccab`, empreinte SHA256 complète identique avant/après ; compatibilité de l’API
CCAB et périmètre projet vérifiés. Tableau et détail vérifiés dans le navigateur,
affichage mobile sans débordement et tableau large en 3840×2160.
La livraison et l’activation 3.2.25 sont attestées séparément par les reçus du RUN
`SCM-CCAB-TABLE-20261119` ; leur préparation ne prouve pas leur réussite.
Source : [change archivé](openspec/changes/archive/2026-11-19-show-project-ccab-incidents-table/).

L’évolution `split-project-incidents-by-resolution` (code non attribué)
répartit les déclarations entre « En cours » et « Résolus ». Le groupe
sélectionné détermine les résultats paginés et se met à jour lors d’un
changement d’état. La règle est définie dans le
[canon System Platform](openspec/specs/system-platform/spec.md#tableau-des-incidents-du-projet).

`list-all-project-incidents` (code non attribué) ajoute le registre global
dans la navigation Projets. Sa première colonne ouvre le registre du projet.
La recherche, la pagination et le flux d’actualisation restent limités aux
projets autorisés. Voir le
[canon System Platform](openspec/specs/system-platform/spec.md#registre-global-des-incidents-des-projets).

[`factorize-incident-register-layout-and-links`](openspec/changes/archive/2026-12-10-factorize-incident-register-layout-and-links/), code non attribué.
Provenance : `refine-incident-tables-and-links`.
Le retrait autorisé et l’index historique 526 sont tracés dans le
[suivi du lot](openspec/changes/archive/2026-12-10-track-incident-archive-factorization/proposal.md).
La qualification du 7 décembre 2026 couvre la coche de résolution, les largeurs
et la troncature des deux registres ainsi que les liens de l’overview vers le
projet et la session sous Chromium et Firefox.

## Publication des fichiers retouchés sous mandat GIT

[`include-edited-preexisting-files-in-git`](openspec/changes/archive/2026-12-07-include-edited-preexisting-files-in-git/), code non attribué.
La qualification du 7 décembre 2026 vérifie sur dépôt et forge de test
la publication intégrale des fichiers retouchés sous GIT, la préservation des
autres entrées de l’index commun et le maintien des tags sous NV.

## Exigences applicables aux correctifs CCAB

`define-ccab-corrective-requirements`, code non attribué. Contrat et consignes
de qualification pour les correctifs agnostiques, résilients, idempotents,
autonomes pour CAB et le LLM et permissifs pour les variantes conformes.
Source de référence : `corrective-incident-queue`.

## CCAB — fichiers préexistants autorisés, 19 novembre2026

`authorize-preexisting-session-files`, code non attribué : mandat d’invocation
CCAB sous SCM/CICD et admission administrative CAS sans réécriture de baseline.
Implémentation en cours ; premiers tests PostgreSQL/Git réussis sur fixtures.
Livraison, activation et retour des déclarants restent distincts et à vérifier
sur les reçus du RUN SCM-CCAB-CORRECTIONS-20261119 et du registre CCAB.
Source : [change](openspec/changes/authorize-preexisting-session-files/).

## Confirmation de déconnexion MCP — 16 novembre 2026

`confirm-stopped-mcp-relay`, code non attribué : constat administratif audité d’une liaison arrêtée et conservation des preuves ; change archivé, vérifié sur l’hôte. Livraison distincte.

## Attente du catalogue MCP — 16 novembre 2026

`prevent-mcp-catalog-reload-loop`, code non attribué : attente du catalogue sans redémarrage répété ni confirmation fictive ; contrôles ciblés sur l’hôte. La reconnexion réelle et la livraison sont distinctes.

## Références responsives par page — 16 novembre 2026

`scope-responsive-profiles-by-page`, code non attribué : références par page, multiplicateurs globaux et mode développeur ; change archivé et contrôles ciblés sur l’hôte. Livraison à vérifier séparément.

## Profils responsives partagés — 16 novembre 2026

`configure-responsive-profiles`, code non attribué : six profils d’échelle de l’interface et des polices, persistés en PostgreSQL et diffusés par Electric. Change archivé et contrôles ciblés sur l’hôte ; livraison à vérifier séparément.

## Adaptation responsive — 16 novembre 2026

[`adapt-cab-responsive-layout`](openspec/changes/archive/2026-11-16-adapt-cab-responsive-layout/), code non attribué : change archivé pour adapter les pages CAB aux écrans contraints en conservant la référence 4K. Spécification, contrôles ciblés sur l’hôte et rapport CAB vérifiés le 16 novembre 2026 ; livraison et activation sont établies séparément par leurs reçus. Attribution du code à traiter ultérieurement par ACL.

```mermaid
flowchart LR
  responsive["adapt-cab-responsive-layout — code non attribué"]
  style responsive fill:#eceff1,stroke:#607d8b,color:#17212b
```

`support-postgresql-17-18-migration`, code non attribué : métapaquets Debian,
référence /etc/cab et migration protégée ; sources dans openspec/changes/archive/2026-11-15-support-postgresql-17-18-migration.
Qualification Docker17→18 réussie le 15 novembre2026 : 52 tables, 30 séquences
et reprise Electric. Preuve : output/scm/pg328/migration-v4.log. Livraison3.2.8
et CABU sont vérifiables séparément par leurs reçus dans SCM-PG17-PG18-328.

`recover-finalization-checks-autonomously`, code non attribué : révision autonome des contrôles et actions de convergence, migration additive0016. Sources : change OpenSpec du même nom ; 13 tests PostgreSQL, 9 tests purs et parcours API réel réussis. Livraison/activation3.2.5 à vérifier séparément.

## SCM — correction de finalisation CLI, 14 novembre2026

`fix-cli-profile-cabu-finalization`, code non attribué : plan codex-cli accepté
et reciblage de patch sur échec CABU connu, sans rejeu. Tests ciblés1+2 réussis ;
source validée3.2.7. La publication et l'activation restent les reçus du RUN
SCM-native-api-326, conservé avec son SID et son échec326.

## SCM — API natives MCP prioritaires, 14 novembre 2026

`native-api-first-mcp-reload`, code non attribué : adaptateurs Codex/Codex CLI
sur socket fournisseur et OpenCode V2, contrôles durables sans rejeu, profils
CLI distincts et accès OS effectifs. Sources : change homonyme, tests ciblés
et recette réelle des SDK. Livraison3.2.6 et première adoption des clients stdio
sont contrôlées séparément par les reçus CAB ; aucune activation déduite du code.

## SCM — arrêt borné et versions en direct, 13 novembre 2026

`bound-mcp-stop-escalation-and-live-versions`, code non attribué : politique
/etc, pidfd et audit, projection Electric minimale et versions dans le bandeau
et Agents. Source : archive `2026-11-13-bound-mcp-stop-escalation-and-live-versions` ; 18 tests ciblés et parcours stdio/navigateurs réussis. Livraison3.2.4, activation et capacités des relais déjà chargés distinctes.

## SCM — reconnexion MCP, 13 novembre 2026

`reload-mcp-connectors-after-cabu`, code non attribué : relais stable, registre
et preuves moteur/catalogue, reçu CABU composé et protection des anciens clients.
Source : archive `2026-11-13-reload-mcp-connectors-after-cabu` ; 5 tests relais, 4 registre, 20 CABU, deux profils stdio, intégration native et navigateurs qualifiés. Livraison3.2.3 et reconnexion réelle restent distinctes. Première reprise native non forcée.

## SCM — preuves et finalisation autonome, 13 novembre 2026

`finalize-runs-from-trusted-evidence`, code non attribué : contrat, producteurs
autorisés, capture et automate indépendant des outils de publication. Source :
archive `2026-11-13-finalize-runs-from-trusted-evidence` ; 6 tests purs, 9 PostgreSQL, 16 historiques et 7 statistiques réussis, parcours réel et Chromium/Firefox. Livraison3.2.2 et activation à constater séparément.
Anciens RUN/imports non migrés, protections conservées. Attribution par ACL
ultérieur, aucune dépendance métier DIU.

## SCM — clôture autonome et archives, 13 novembre 2026

`automate-proven-run-closure`, code non attribué : worker et commande communs,
protection des imports/services, icônes et page Archives. Source : change
OpenSpec archivé `2026-11-13-automate-proven-run-closure` ; 16 tests métier et 7 régressions, worker réel et Chromium/Firefox qualifiés. Livraison3.1.4 et activation à constater séparément.
Migration additive de projection et table session_archives, aucune suppression
de RUN ni levée d'IMPORT_PROTECTED. Attribution ultérieure par ACL.

## SCM — clôture historique, 13 novembre 2026

`regularize-historical-archived-runs`, code non attribué : mécanisme explicite
sur preuves locales pour les RUN directs anciens. Source : change OpenSpec
archivé `2026-11-13-regularize-historical-archived-runs` ; 6 tests métier, 7 régressions et parcours public isolé réussis. Livraison3.1.3 et activation à constater séparément.
Régularisation ciblée des deux RUN Zsh DIU après activation, sans rejeu.

## SCM — permissions CAB, 11 novembre 2026

`support-reporting-external-group-mode` : lot reporting et exécution externe
archivé, qualifié localement ; livraison et activation à vérifier.
`support-cab-permission-resilience` : généralisation archivée et qualifiée en
source ; livraison 2.7.4 et activation restent à vérifier.

## SCM — prévol externe et continuité SGS, 11 novembre 2026

`reconcile-external-preflight-failure`, code non attribué : ARCHIVÉ et testé
en source ; recette OpenCode/collecteur/SGS isolée réussie après handoff.
La livraison, l’activation CABU et la reprise de l’appel historique restent à vérifier.

## SCM — coordination autonome, 11 novembre 2026

`enable-autonomous-session-coordination`, code non attribué : ARCHIVÉ, source2.7.0 qualifiée.
Ownership codeur, transport natif, boîte durable, accès partagés et prompts alignés ;
qualification source vérifiée ; livraison CAB2.7.0 et activation à constater séparément.

## SCM — autonomie du codeur, 11 novembre 2026

Change `enable-autonomous-coding-mandates`, code non attribué : ARCHIVÉ, qualification source réalisée.
Preuves : `openspec/changes/archive/2026-11-11-enable-autonomous-coding-mandates/VALIDATION.md` ;
limites historiques explicites, publication et activation encore à vérifier.
Mandat initial, décisions préalables développeur/orchestrateur, quatre exceptions,
exécution isolée et revue finale liée aux sources/tests. Qualification et activation
restent distinctes ; aucun autre change ni RUN n’est clôturé par cette évolution.

## Retrait après annulation d’un accès non attribué — SCM

[reconcile-ungranted-cancelled-access](openspec/changes/archive/2026-11-11-reconcile-ungranted-cancelled-access/) : correctif générique archivé ; tests ciblés réussis, campagne élargie 611/612 avec reprise isolée réussie du test de démarrage ; livraison et activation restent à vérifier.


## Annulation native après refus attestés — SCM

[reconcile-cancelled-validation-after-refusals](openspec/changes/archive/2026-11-11-reconcile-cancelled-validation-after-refusals/) : correctif archivé pour une validation annulée avec suffixe sans effet ; livraison et activation à vérifier ; code non attribué.

## Nettoyage contrôlé des fichiers du projet

[Nettoyage contrôlé direct et piloté](openspec/changes/archive/2026-12-05-add-project-cleanup-prompts-and-orientation/),
code non attribué. NCP et NCPP ont été qualifiés en recette avec DOP/DOPP
et l’index du catalogue. La validation de toute suppression reste réservée
au développeur. La publication et l’activation suivent les reçus CAB.

## Travail En Direct

[Coordination CAB et Nettoyage des revalidations](openspec/changes/archive/2026-12-04-consolidate-cab-coordination-and-revalidation-cleanup/),
code non attribué. Les parcours RCAM et RCAMP imposent le passage 10 avant
clôture. Catalogue qualifié en recette, publication et activation suivies
sur les reçus CAB.

[Atelier des essais sous /tmp et nettoyage vérifié](openspec/changes/archive/2026-12-04-enforce-tmp-test-workshops-and-cleanup/),
code non attribué. Recettes hôte TED, Chromium et PostgreSQL et garde-fous de
publication qualifiés le 4 décembre 2026. Le retrait Git et l’activation se
vérifient sur leurs reçus.

[Aligner la version effective de TED et des sources](openspec/changes/archive/2026-12-04-align-ted-host-and-source-versions/),
code non attribué. Le change ajoute l’alignement après report et qualifie
le prévol, la reprise, NV et le catalogue avec manifeste antérieur. Les
preuves de publication et d’installation suivent les reçus CAB.

Le [change de remplacement](openspec/changes/archive/2026-12-04-support-cab-catalogue-in-ted/)
reprend la qualification des déploiements locaux, les preuves d’essai et
le report contrôlé. Il reconnaît le manifeste officiel de CAB et ajoute un
accès borné à son catalogue actif. La qualification, le retrait historique,
la publication et l’installation se vérifient sur les reçus CAB.

[`qualify-debian-cab-runtime-with-ted`](openspec/changes/archive/2026-12-05-qualify-debian-cab-runtime-with-ted/),
code non attribué. Qualification du manifeste et du runtime Python du
paquet CAB, copie privée et validation du prévol après CABU.

[`qualify-cab-web-and-python-with-ted`](openspec/changes/archive/2026-12-07-qualify-cab-web-and-python-with-ted/),
code non attribué. Le profil du paquet admet désormais les modifications
frontales et mixtes. La recette Chromium du 7 décembre 2026 lie le
frontend compilé, le module Python des incidents et le rendu consultable sur
l’hôte. L’activation générale suit le reçu CABU.

## Atelier et permissions de groupe — SCM

[support-group-atelier-jobs](openspec/changes/archive/2026-11-10-support-group-atelier-jobs/) : compatibilité des reçus d’atelier avec la normalisation DIU ; archivage effectué, livraison et activation à vérifier. Code non attribué.
Raccordement commun du 9 novembre 2026 : `unify-session-coordination-adapter`, ARCHIVÉ,
code non attribué ; réalisation source et validations propres au projet cab
vérifiées, rapport individuel vérifié ; livraison distincte à constater. [Tâches](openspec/changes/archive/2026-11-09-unify-session-coordination-adapter/tasks.md).

Correctif SCM du 9 novembre 2026 : `reconcile-hmac-key-permissions`, ARCHIVÉ,
code non attribué ; droits `0770` du groupe vérifié, 4/4 tâches source et
rapport individuel validés. CI/CD, correctif DIU et CABU à vérifier séparément.
[Archive](openspec/changes/archive/2026-11-09-reconcile-hmac-key-permissions/tasks.md).

## Projection du nettoyage — SCM 2.4.40

[optimize-erasure-projection](openspec/changes/archive/2026-11-08-optimize-erasure-projection/) : code non attribué, portée et pairs comparés en lecture seule ; publication, activation et durée de reprise réelle à vérifier.

## Journal et reprise propriétaire — SCM 2.4.39

[preserve-retained-approval-journal](openspec/changes/archive/2026-11-08-preserve-retained-approval-journal/) : code non attribué, tests ciblés validés ; publication, activation et reprise C08 restent à vérifier. La provenance des deux événements postérieurs à l’incident demeure non établie.

## Simplification du nettoyage — archivé

[simplify-terminal-cleanup](openspec/changes/archive/2026-11-24-simplify-terminal-cleanup/), code non attribué. La commande `session.cleanup` est qualifiée sur PostgreSQL isolé et la compatibilité du reçu historique sur données de test. La livraison, l’activation et les opérations sur les cibles réelles suivent leurs propres reçus.

## Diagnostic du reçu propriétaire — archivé

[diagnose-frozen-owner-erasure](openspec/changes/archive/2026-11-24-diagnose-frozen-owner-erasure/) : diagnostic sans mutation et reprise du même reçu qualifiés en fixture. La [qualification du 24 novembre 2026](openspec/changes/archive/2026-11-24-diagnose-frozen-owner-erasure/QUALIFICATION.md) documente aussi le dernier état historique retrouvé du reçu réel.

## Retrait SGS des changes clos — SCM 2.4.38

[remove-released-open-report-snapshots](openspec/changes/archive/2026-11-08-remove-released-open-report-snapshots/), code non attribué : contrôleur et SGS qualifiés en environnement isolé ; publication, activation et retraits PA10/C97 restent à vérifier.

## Reprise propriétaire figée — SCM 2.4.37

[recover-frozen-owner-sentinel-compat](openspec/changes/archive/2026-11-08-recover-frozen-owner-sentinel-compat/), code non attribué : contrôles et tests ciblés validés ; reprise réelle, publication et activation à vérifier.

## Identités sentinelles — SCM 2.4.36

[exclude-sentinel-identities-from-change-erasure](openspec/changes/archive/2026-11-08-exclude-sentinel-identities-from-change-erasure/), code non attribué : garde ciblée et pairs qualifiés ; reprise PA02 distincte.

## Relevé natif SGS — SCM 2.4.35

[document-sgs-native-snapshot-revision](openspec/changes/archive/2026-11-08-document-sgs-native-snapshot-revision/), code non attribué : procédure vérifiée sur les clôtures CISM1 et CISM2 ; publication et activation à vérifier.

## Copies de rapports complétés — SCM 2.4.34

[retain-updated-report-copies](openspec/changes/archive/2026-11-08-retain-updated-report-copies/), code non attribué : copies distinctes testées ; publication et activation à vérifier.

## Clôture directe ciblée — SCM 2.4.34

[isolate-direct-session-finalization](openspec/changes/archive/2026-11-08-isolate-direct-session-finalization/), code non attribué : tests ciblés validés ; historique piloté du même RUN encore protégé, publication et activation à vérifier.

## Expurgation des preuves — SCM 2.4.33

[redact-retired-protocol-evidence](openspec/changes/archive/2026-11-08-redact-retired-protocol-evidence/), code non attribué : preuves conservées avec relevé des empreintes avant/après ; publication et activation à vérifier.

## Observation SGS légère — SCM 2.4.31

[optimize-direct-session-observation](openspec/changes/archive/2026-11-08-optimize-direct-session-observation/), code non attribué : tests ciblés validés, publication et activation à vérifier.

## Retrait de la propagation historique — SCM 2.4.30

[retire-local-protocol-propagator](openspec/changes/archive/2026-11-08-retire-local-protocol-propagator/), code non attribué : tests ciblés validés ; livraison et activation à vérifier.

## Sessions directes et pilotées — SCM 2.4.29

[show-direct-and-piloted-runs](openspec/changes/archive/2026-11-08-show-direct-and-piloted-runs/) : code non attribué ; archivé et tests ciblés validés, publication et activation à vérifier.

## Visibilité de l’atelier — SCM 2.4.28

[document-atelier-mcp-session-policy](openspec/changes/archive/2026-11-08-document-atelier-mcp-session-policy/), code non attribué : diagnostic de politique du SID et correction bornée ; contrôles ciblés validés le 8 novembre 2026. Publication et activation à vérifier séparément ; attribution ACL ultérieure.

## Décision orchestrateur — SCM 2.4.27

[document-orchestrator-decision-route](openspec/changes/archive/2026-11-08-document-orchestrator-decision-route/), code non attribué : route et reprise documentées, distribution vérifiée le 8 novembre 2026. Publication et activation à vérifier séparément ; attribution ACL ultérieure.

## Preuves de l’outbox CCAB — SCM 2.4.26

[validate-ccab-outbox-evidence](openspec/changes/archive/2026-11-08-validate-ccab-outbox-evidence/), code non attribué : validation des preuves avant mise en file et correction ciblée historique ; tests locaux réussis le 8 novembre 2026. Publication, activation et reprise réelle à vérifier séparément ; attribution ACL ultérieure.

## Digest natif write — SCM 2.4.25

[document-native-write-digest](openspec/changes/archive/2026-11-08-document-native-write-digest/), code non attribué : schéma write, sérialisation JavaScript compacte et vecteur testés le 8 novembre 2026. Publication et activation à vérifier séparément ; attribution ACL ultérieure.

## Rejet après tour clos — SCM 2.4.24

[qualify-rejected-closed-turn](openspec/changes/archive/2026-11-08-qualify-rejected-closed-turn/), code non attribué : qualification d’un tour clos sans effet avec rejet avant le tour suivant et confirmation native ultérieure ; tests ciblés réussis. Publication et activation à vérifier séparément ; attribution ACL ultérieure.

## Alignement des commandes — SCM 2.4.23

[align-sgs-command-release](openspec/changes/archive/2026-11-08-align-sgs-command-release/), code non attribué : frontmatter SGS aligné et contrôle des quatre commandes ; tests ciblés réussis le 8 novembre 2026. Publication et activation à vérifier séparément ; attribution ACL ultérieure.

## Lecture de l’atelier du RUN — SCM 2.4.22

[allow-owned-atelier-read-scope](openspec/changes/archive/2026-11-08-allow-owned-atelier-read-scope/), code non attribué : lecture canonique propre dans une extension compatible ; tests ciblés validés le 8 novembre 2026. Publication et activation à vérifier séparément ; attribution ACL ultérieure.

## Clés protégées SCM2.4.10
[preserve-protected-identity-map-entries](openspec/changes/archive/2026-11-07-preserve-protected-identity-map-entries/) : correction des clés secondaires et réparation exacte42opérations/38accès clos, conservant les progrès et les once.

## Admission conservée SCM2.4.9
[preserve-admitted-dependencies-after-erasure](openspec/changes/archive/2026-11-07-preserve-admitted-dependencies-after-erasure/) : restauration PA01 après purge43/8, aucune dépendance effacée ou inventée, récupération bornée puis CABU.

## Propriété primaire SCM2.4.8
[retain-primary-ownership-in-retired-erasure](openspec/changes/archive/2026-11-07-retain-primary-ownership-in-retired-erasure/) : conservation des8RUN, collisions historiques et sentinelles ; reprise du même reçu43/8.

## Conservation des pairs SCM2.4.7
[retain-protected-peer-audit-references](openspec/changes/archive/2026-11-07-retain-protected-peer-audit-references/) : correctif minimal du codec, sans effacement des références nécessaires aux8RUN protégés.

## Rétention partagée et essais SCM2.4.6

[protect-shared-retired-identities-and-test-routing](openspec/changes/archive/2026-11-07-protect-shared-retired-identities-and-test-routing/), code non attribué : conservation des références de lectures partagées, reprise avant application, priorité atelier et retrait propriétaire non émis. Même transaction43/8 ; archivage du chat C12 conditionné à l’absence CAB.


## Entretien des RUN fermés SCM2.4.5

[clean-retired-run-batches](openspec/changes/archive/2026-11-07-clean-retired-run-batches/), code non attribué : portée explicite de RUN fermés, aliases historiques, protections des chats/RUN conservés ; effacement authentifié et preuve de préservation. Prévol réel43RUN/88changes à retirer,8RUN protégés. Les opérations réelles restent distinctes de la qualification source.


## Ressources atelier SCM2.4.4

[reconcile-external-browser-stage-leases](openspec/changes/archive/2026-12-23-reconcile-external-browser-stage-leases/), code non attribué. Change archivé. Chromium, Firefox et nettoyage qualifiés sur le banc Docker externe. Activation et retour suivent les reçus CCAB.

[rebase-active-ted-with-applied-migration-after-cabu](openspec/changes/archive/2026-12-23-rebase-active-ted-with-applied-migration-after-cabu/), code non attribué. Change archivé. Dix-huit tests dont la conservation d’une migration et des données sur PostgreSQL isolé. CABU et retour restent à vérifier.

[rebase-active-ted-after-attested-cabu](openspec/changes/archive/2026-12-23-rebase-active-ted-after-attested-cabu/), code non attribué. Change archivé. Le delta et quinze contrôles d’atelier ont réussi. L’activation et la recette du RUN déclarant suivent les reçus CCAB.

[reconcile-ted-candidate-browser-stage-leases](openspec/changes/archive/2026-12-31-reconcile-ted-candidate-browser-stage-leases/), code non attribué. Correctif CCAB de restitution des baux navigateur à partir de la preuve native TED candidate, avec arrêt et propreté de l’atelier vérifiés.

[reconcile-local-browser-stage-leases](openspec/changes/archive/2026-12-23-reconcile-local-browser-stage-leases/), code non attribué. Change archivé. Le delta OpenSpec et les cinq contrôles d’atelier ont réussi. L’activation et la recette du RUN déclarant suivent les reçus CCAB.

[expose-devops-resources-in-atelier](openspec/changes/archive/2026-11-07-expose-devops-resources-in-atelier/), code non attribué : inventaire DEVOPS, runtimes RO, catalogue et reprise idempotente. Qualification locale réelle Python/Cython/Nuitka et ressources locales ; preuves externes distinctes. Livraison et activation suivent leurs reçus.


## Enveloppe d’effacement SCM2.4.3

[separate-erasure-authority-and-candidates](openspec/changes/archive/2026-11-07-separate-erasure-authority-and-candidates/), code non attribué : source qualifiée,84tests. Autorisation immuable/portée effective attestée, candidats privés référencés et compaction avant redémarrage. Prévol C12 réel47candidats/166Mo, reçu estimé15,6Mo ; publication, CABU et PURGED distincts.


## Codecs historiques SCM2.4.2

[cover-legacy-erasure-identity-lists](openspec/changes/archive/2026-11-07-cover-legacy-erasure-identity-lists/), code non attribué : source qualifiée,81tests ciblés et inventaire réel47candidats. Listes typées et récupération STOPPING avant projection ; publication, CABU et PURGED distincts.


## Reprise propriétaire SCM2.4.1

[resume-large-owner-erasure-receipt](openspec/changes/archive/2026-11-07-resume-large-owner-erasure-receipt/), code non attribué : source qualifiée ; reçu128Mio, marqueur signé, absence exhaustive accélérée et compatibilité du helper avec runtime2.4.0. Incidents C12/PA01 suivis dans CCAB. Publication, CABU et PURGED restent prouvés séparément.


## Évolution consolidée SCM 2.4.0

[evolve-cab-autonomous-runtime-and-telemetry](openspec/changes/archive/2026-11-07-evolve-cab-autonomous-runtime-and-telemetry/),
code non attribué : ARCHIVÉ, huit catégories réalisées et qualifiées sur les
contrôles ciblés ; STATISTICS.md généré par SGS2.4.0 avec télémétrie Codex.
SGS/CCAB permanents, autonomie/ateliers, CAB direct, effacement
multi-compte, Web Monitor et distribution cohérente. Les reçus de publication
et CABU prouvent séparément livraison et activation ; C12 conserve son reçu
SEALED jusqu’à l’activation vérifiée du worker propriétaire. Aucun RUN pair
en cours ne peut être purgé. Convergence des codes ultérieure par ACL.

## Lecture legacy SCM 2.3.10

[accept-legacy-terminal-erasure-receipts](openspec/changes/archive/2026-11-06-accept-legacy-terminal-erasure-receipts/), code non attribué : ARCHIVÉ, source qualifiée. Compatibilité des terminaisons historiques qualifiées ; activation distincte, priorité au seul cleanup C12 avant2.4. Convergence ACL ultérieure.

## Effacement multi-owner SCM 2.3.9

[qualify-multi-owner-change-erasure](openspec/changes/archive/2026-11-06-qualify-multi-owner-change-erasure/), code non attribué : ARCHIVÉ, source qualifiée. Inventaire et revue bornés au seul change ; qualification, publication et activation distinctes. Convergence ACL ultérieure.

## Projections publiques SCM 2.3.8

[redact-work-access-tokens](openspec/changes/archive/2026-11-06-redact-work-access-tokens/), code non attribué : ARCHIVÉ, source qualifiée. Masquage GET sans mutation des capacités ; qualification, publication et activation distinctes. Convergence ACL ultérieure.

## Adoption privée SCM2.3.7

[adopt-identical-private-runtime-registry](openspec/changes/archive/2026-11-06-adopt-identical-private-runtime-registry/),
code non attribué : ARCHIVÉ, source qualifiée. Registre orphelin identique adopté sous preuve
du même reçu, sans mutation des états divergents. Qualification/livraison
et activation distinctes. C12 conserve son runtime236 jusqu’à frontière sûre.
Convergence ACL ultérieure.

## Reprises SCM2.3.6

[seal-quarantined-port-probe-transport](openspec/changes/archive/2026-11-06-seal-quarantined-port-probe-transport/),
code non attribué : ARCHIVÉ, source qualifiée. Carrier de sonde exact, reçu CABU classique et
provenance CLI ; vise la reprise C12 avant les chantiers2.4.0. Qualification,
livraison et activation distinctes. Convergence ACL ultérieure.

## Reprises CABU SCM2.3.5

[recover-offline-legacy-cabu-migration](openspec/changes/archive/2026-11-06-recover-offline-legacy-cabu-migration/),
code non attribué : ARCHIVÉ, source qualifiée. Migration legacy hors ligne, reprise du reçu et
repli fidèle ; corrige aussi le sceau de sockets tiers de la sonde C12.
Qualification/livraison/activation distinctes. Convergence ACL ultérieure.

## Attribution native SCM2.3.4

[attribute-native-port-probe-infrastructure](openspec/changes/archive/2026-11-06-attribute-native-port-probe-infrastructure/),
code non attribué : ARCHIVÉ, source qualifiée. Corrige la qualification des ancêtres/client OC
dans les sondes de port, sous les protections2.3.3 ; livraison et activation
restent à prouver. Convergence ACL ultérieure.

## Frontières historiques SCM 2.3.3

[reconcile-historical-owner-boundaries](openspec/changes/archive/2026-11-06-reconcile-historical-owner-boundaries/), code non attribué : ARCHIVÉ, source qualifiée.
Retraite de rejets anciens, corrélation des mandats et port après reboot.
PA01 réconcilié par voies existantes ; C12 conserve ses protections jusqu’à
activation et preuves propriétaires. Convergence ACL ultérieure.

## Contrats SGS et suivi de session — SCM 2.3.2

[fix-sgs-report-isolation-and-compatibility](openspec/changes/archive/2026-11-06-fix-sgs-report-isolation-and-compatibility/), code non attribué : ARCHIVÉ — CLOS.
Isolation CHANGE/global, preuves stdin, ressources REPORT bornées, rapports
historiques, agents libres, suivi à l’amorçage et nettoyage statistique ciblé.
Qualification et archivage normaux réussis ; rapport individuel vérifié.
Delta global refusé pour contrat incompatible, couple préservé, sans blocage
de clôture. Livraison viaDIU prévue par SCM ; résultat distant vérifié à son
issue, sans activation. Voir QUALIFICATION.md du change.
Attribution définitive et convergence des sous-lots par ACL ultérieure.

```mermaid
flowchart LR
  sgsFixes["fix-sgs-report-isolation-and-compatibility<br/>code non attribué — ARCHIVÉ / CLOS"]
  classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
  class sgsFixes provisional
```


## Statistiques réutilisables SCM — 5 novembre 2026

[add-reusable-project-statistics](openspec/changes/archive/2026-11-05-add-reusable-project-statistics/), code non attribué : ARCHIVÉ — CLOS.
Moteur Python, skill CAB, commande SGS et carte Statistiques du moniteur.
Interface CLI/JSON agnostique des agents et orchestrateurs, avec QUERY sans
mutation.185tests Python et1284tests Node réussis, Chromium/Firefox qualifiés ;
Archivage et nettoyage du bilan réussis. Publication GitHub2.3.0 vérifiée,
commit af940d26 et branche réconciliée d2dd0b33 ; Forgejo indisponible, GitLab
non configuré. Le global177archives a été vérifié sous le contrat du recalcul ;
son empreinte diverge du SGS courant, sans bloquer la clôture. La clôture
2.3.1 est qualifiée : rapport individuel amendé, DELTA global tenté et refusé
pour contrat divergent, couple préservé. Cette limite ne bloque pas SCM.
Toutes les versions courantes sont alignées sur 2.3.1 ; livraison via DIU et
nouveau tag v2.3.1, sans activation.
Voir QUALIFICATION.md du change pour la portée et les résultats datés.
Attribution et normalisation définitive par ACL ultérieure.

```mermaid
flowchart LR
    reusableStatistics["add-reusable-project-statistics<br/>code non attribué — ARCHIVÉ / CLOS"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class reusableStatistics provisional
```

## Effacement terminal SCM 2.2.40

[purge-change-state-after-opencode-cleanup](openspec/changes/archive/2026-11-05-purge-change-state-after-opencode-cleanup/), code non attribué : source qualifiée, archivage SCM.
1068 tests produit réussis ; purge ciblée après nettoyage OC, réancrage authentifié,
pairs et protections conservés. Publication, CABU et reprise métier distincts ;
voir QUALIFICATION.md et DELIVERY.md. Convergence ACL ultérieure.

## Payloads générés SCM 2.2.39

[document-generated-build-payload-preflight](openspec/changes/archive/2026-11-05-document-generated-build-payload-preflight/), code non attribué : ARCHIVÉ, documentation qualifiée.
Prévalidation des octets rendus par langage,constants d’échappement etJSON
produit correctement ; reprise sur artefact observé sans rebuild implicite.
255tests finaux ciblés sur70empreintes, runtime inchangé hors versions.
Publication,CABU et reprise métier séparées ; voir QUALIFICATION.md.
Convergence ACL ultérieure, aucune attribution de code implicite.

```mermaid
flowchart LR
    generatedPayload["document-generated-build-payload-preflight<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class generatedPayload provisional
```

## Diagnostics autonomes SCM 2.2.38

[document-autonomous-owner-diagnostics](openspec/changes/archive/2026-11-05-document-autonomous-owner-diagnostics/), code non attribué : ARCHIVÉ, contrat documentaire qualifié.
Cinq références ciblées : sources courantes,policy couvrante,formes/empreintes,
PENDING après retrait et niveaux de preuve d’exécution ; routage skill/plugin/
commande et gate terminal explicites.255tests finaux ciblés réussis sur70empreintes,
runtime inchangé hors versions. Publication,activation et reprise métier séparées.
Voir QUALIFICATION.md ; convergence ACL ultérieure, aucune attribution implicite.

```mermaid
flowchart LR
    autonomousDiagnostics["document-autonomous-owner-diagnostics<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class autonomousDiagnostics provisional
```

## Préparation sans ambiguïté SCM 2.2.37

[clarify-effective-revisions-and-shell-carrier](openspec/changes/archive/2026-11-05-clarify-effective-revisions-and-shell-carrier/), code non attribué : ARCHIVÉ, contrat documentaire qualifié.
Révision effective = max des recouvrements ; transport scellé des scripts
composés même courts ; gardes et historique conservés.255tests finaux ciblés
réussis sur70empreintes ; runtime/tests identiques à2.2.36 hors versions.
Publication, activation et reprise PA01 séparées ; voir QUALIFICATION.md.
Convergence ACL ultérieure, aucune attribution de code.

```mermaid
flowchart LR
    unambiguousPreparation["clarify-effective-revisions-and-shell-carrier<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class unambiguousPreparation provisional
```

## Délai de notification SCM 2.2.36

[bound-notification-admission-response](openspec/changes/archive/2026-11-05-bound-notification-admission-response/), code non attribué : ARCHIVÉ, correctif source qualifié.
Notification10s sous lease15s, lectures2s conservées ;997cas uniques réussis
sur71empreintes figées. Trois incidents antérieurs de démarrage du banc sont explicités ; dernière
campagne complète réussie sans modification du code. Publication, activation
et reprise PA01 distinctes ; voir QUALIFICATION.md. Convergence ACL ultérieure.

```mermaid
flowchart LR
    notificationDeadline["bound-notification-admission-response<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class notificationDeadline provisional
```

## Résultat vérifié de réconciliation SCM 2.2.35

[verify-reconciliation-delivery-outcome](openspec/changes/archive/2026-11-05-verify-reconciliation-delivery-outcome/), code non attribué : ARCHIVÉ, source2.2.35 qualifiée.
Résultat et clôture liés aux postconditions, sans faux rétablissement d’une
notification non livrée ;992tests finaux uniques réussis sur71empreintes figées.
Budgets/gardes/historique conservés. Publication,activation et choix opérants
distincts ; voir QUALIFICATION.md. Attribution/normalisation ACL ultérieure.

```mermaid
flowchart LR
    deliveryOutcome["verify-reconciliation-delivery-outcome<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class deliveryOutcome provisional
```

## Retrait Write V2 refusé SCM 2.2.34

[withdraw-rejected-native-write](openspec/changes/archive/2026-11-05-withdraw-rejected-native-write/), code non attribué : ARCHIVÉ, source2.2.34 qualifiée.
Projection Write/call/ACK et preuve path/content sous permissionedit, sans
conversion ni exécution d’input divergent ;975tests finaux uniques réussis sur
72empreintes de code inchangées. Parent conservé au retrait, libération séparée.
Publication,activation et choix owner distincts ; voir QUALIFICATION.md. ACL ultérieure.

```mermaid
flowchart LR
    rejectedWrite["withdraw-rejected-native-write<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class rejectedWrite provisional
```

## Retrait d’un membre dédié SCM 2.2.33

[withdraw-rejected-dedicated-access-member](openspec/changes/archive/2026-11-05-withdraw-rejected-dedicated-access-member/), code non attribué : ARCHIVÉ, source2.2.33 qualifiée.
Garde recovery monomembre dédiée sous ACK204, retrait puis libération sous
reçus distincts ;918tests finaux uniques réussis. Parent conservé au retrait,
aucun token/once inventé. Publication, activation et récupération opérante
distinctes ; voir QUALIFICATION.md. Attribution/normalisation ACL ultérieure.

```mermaid
flowchart LR
    dedicatedWithdrawal["withdraw-rejected-dedicated-access-member<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class dedicatedWithdrawal provisional
```

## Libération déléguée après compactage SCM 2.2.32

[delegate-held-access-release-without-token](openspec/changes/archive/2026-11-04-delegate-held-access-release-without-token/), code non attribué : ARCHIVÉ, source2.2.32 qualifiée.
Action owner release-access, token/fencing liés en interne et empreinte stable,
route/gardes ordinaires conservées ;897tests finaux uniques réussis. Publication,
activation et libération opérante distinctes ; voir QUALIFICATION.md. ACL ultérieure.

```mermaid
flowchart LR
    ownerRelease["delegate-held-access-release-without-token<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class ownerRelease provisional
```

## Recommandation de notification SCM 2.2.31

[qualify-stalled-notification-recommendation](openspec/changes/archive/2026-11-04-qualify-stalled-notification-recommendation/), code non attribué : ARCHIVÉ, source2.2.31 qualifiée.
Choix de recommandation par sous-état stalled, sans action automatique ni levée
de readiness/garde ;355tests finaux uniques réussis. Publication, activation et
récupération opérante distinctes ; voir QUALIFICATION.md. Attribution ACL ultérieure.

```mermaid
flowchart LR
    notificationAdvice["qualify-stalled-notification-recommendation<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class notificationAdvice provisional
```

## Retrait avec parent référencé SCM 2.2.30

[withdraw-rejected-edit-with-referenced-parent](openspec/changes/archive/2026-11-04-withdraw-rejected-edit-with-referenced-parent/), code non attribué : ARCHIVÉ, source2.2.30 qualifiée.
Retrait propriétaire shell/edit refusé avant once, parent HELD référencé sans
membership conservé.873tests finaux uniques réussis ; gardes d’émission et
identités exactes inchangées. Publication, activation et retrait propriétaire
distincts ; voir QUALIFICATION.md. Attribution/normalisation ACL ultérieure.

```mermaid
flowchart LR
    referencedWithdrawal["withdraw-rejected-edit-with-referenced-parent<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class referencedWithdrawal provisional
```

## Accord permanent de restauration ASK SCM 2.2.29

[authorize-bounded-native-ask-maintenance](openspec/changes/archive/2026-11-04-authorize-bounded-native-ask-maintenance/), code non attribué : ARCHIVÉ, source2.2.29 qualifiée.
Mandat partagé permanent du développeur dans skills/plugin/commandes, sans
nouvelle sollicitation par session ; gardes et moteurs inchangés hors version.
347tests finaux uniques réussis. Publication, activation et reprise métier
distinctes ; voir QUALIFICATION.md. Attribution/normalisation par ACL ultérieure.

```mermaid
flowchart LR
    askAuthority["authorize-bounded-native-ask-maintenance<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class askAuthority provisional
```

## ASK effectif et revue ciblée SCM 2.2.28

[enforce-effective-native-ask](openspec/changes/archive/2026-11-04-enforce-effective-native-ask/), code non attribué : ARCHIVÉ, source2.2.28 qualifiée.
Audit des grants sauvegardés, maintenance API bornée et revue de lecture sans
liaison rétroactive ;854tests finaux uniques réussis. Parent et protections
conservés. Publication, CABU et reprise propriétaire distincts ; voir
QUALIFICATION.md. Normalisation définitive par ACL ultérieure.

```mermaid
flowchart LR
    effectiveAsk["enforce-effective-native-ask<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class effectiveAsk provisional
```

## Annulation Code Mode SCM 2.2.27

[qualify-formatted-native-cancellation](openspec/changes/archive/2026-11-04-qualify-formatted-native-cancellation/), code non attribué : ARCHIVÉ, source2.2.27 qualifiée.
Matcher lexical fermé et diagnostics sans effet ;769tests uniques finaux réussis.
Identités, quiescence et autres protections conservées. Publication/activation
et convergence native distinctes ; QUALIFICATION.md du change. ACL ultérieure.

```mermaid
flowchart LR
    cancelFormatting["qualify-formatted-native-cancellation<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class cancelFormatting provisional
```

## Lectures et retrait SCM 2.2.26

[recognize-native-reads-during-rejected-withdrawal](openspec/changes/archive/2026-11-04-recognize-native-reads-during-rejected-withdrawal/), code non attribué : ARCHIVÉ, source2.2.26 qualifiée.
Read V2 sans mutation distingué des effets ;745tests uniques finaux réussis.
Rejet/ACK/frontières et parent conservés. Publication/activation distinctes ;
voir QUALIFICATION.md du change. Attribution ultérieure par ACL.

```mermaid
flowchart LR
    readObservation["recognize-native-reads-during-rejected-withdrawal<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class readObservation provisional
```

## Retrait edit attaché SCM 2.2.25

[retire-rejected-attached-edit-with-cancelled-history](openspec/changes/archive/2026-11-04-retire-rejected-attached-edit-with-cancelled-history/), code non attribué : ARCHIVÉ, source2.2.25 qualifiée.
Deux gardes ciblées, historique CANCELLED sans émission et retrait edit qualifié ;
655tests uniques finaux réussis, parent et émission crossSID protégés.
Publication/activation distinctes ; voir QUALIFICATION.md du change. ACL ultérieure.

```mermaid
flowchart LR
    attachedEdit["retire-rejected-attached-edit-with-cancelled-history<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class attachedEdit provisional
```

## Réconciliation autonome SCM 2.2.24

[document-autonomous-owner-reconciliation](openspec/changes/archive/2026-11-04-document-autonomous-owner-reconciliation/), code non attribué : ARCHIVÉ, source2.2.24 qualifiée.
Reprise propriétaire, API versus appairage et portée du résumé BLOCKED ;
615tests uniques réussis, moteurs inchangés hors version. Prévol C12 READY
sous2.2.23 et préparation reprise ; publication/activation24 distinctes.
Voir QUALIFICATION.md du change. Attribution ultérieure par ACL.

```mermaid
flowchart LR
    ownerRecovery["document-autonomous-owner-reconciliation<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class ownerRecovery provisional
```

## Accord permanent MCP SCM 2.2.23

[document-standing-bounded-mcp-recovery](openspec/changes/archive/2026-11-04-document-standing-bounded-mcp-recovery/), code non attribué : ARCHIVÉ, source2.2.23 qualifiée.
Politique bornée distribuée dans skills, plugin et commandes ;248tests uniques
réussis, moteurs inchangés hors version. Publication/activation distinctes ;
voir QUALIFICATION.md du change. Attribution ultérieure par ACL.

```mermaid
flowchart LR
    standingMcp["document-standing-bounded-mcp-recovery<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class standingMcp provisional
```

## Reprise des transitions SCM 2.2.22

[clarify-transient-run-transition-retries](openspec/changes/archive/2026-11-04-clarify-transient-run-transition-retries/), code non attribué : ARCHIVÉ, source2.2.22 qualifiée.
Routage de la course BUSY/STABLE et contrôle des identités entre unités ;
622tests uniques finaux réussis, moteurs inchangés hors version.
Publication/activation distinctes ; voir QUALIFICATION.md du change. Attribution par ACL ultérieure.

```mermaid
flowchart LR
    transientRun["clarify-transient-run-transition-retries<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class transientRun provisional
```

## Documentation de pilotage SCM 2.2.21

[clarify-pilot-state-decisions-and-submission](openspec/changes/archive/2026-11-04-clarify-pilot-state-decisions-and-submission/), code non attribué : ARCHIVÉ, source2.2.21 qualifiée.
54 situations et parcours court ; moteurs inchangés hors version,405 tests uniques réussis.
Publication et activation distinctes ; COVERAGE.md/QUALIFICATION.md du change.

## Convergence NOT_ADMITTED SCM 2.2.20

[reconcile-not-admitted-after-broker-transition](openspec/changes/archive/2026-11-04-reconcile-not-admitted-after-broker-transition/), code non attribué : ARCHIVÉ, source2.2.20 qualifiée.
Readiness absente503 et retrait terminal sans décision ;762 tests uniques réussis.
Publication/activation distinctes, voir QUALIFICATION.md du change.

## Retrait attaché SCM 2.2.19

[withdraw-rejected-attached-shell](openspec/changes/archive/2026-11-04-withdraw-rejected-attached-shell/), code non attribué : ARCHIVÉ, source2.2.19 qualifiée.
Retrait isolé du shell refusé, parent HELD conservé ;738 tests finaux uniques réussis.
Publication et activation distinctes ; voir QUALIFICATION.md du change.

## Assertion native SCM 2.2.18

[recognize-literal-discovery-path-assertion](openspec/changes/archive/2026-11-04-recognize-literal-discovery-path-assertion/), code non attribué : ARCHIVÉ, source 2.2.18 qualifiée.
Wrapper réel reconnu ; admission anticipée prouvée sur native isolée ;333 tests réussis. Livraison distincte.

## Projection native SCM2.2.17

[recognize-awaited-codemode-discovery](openspec/changes/archive/2026-11-04-recognize-awaited-codemode-discovery/), code non attribué : ARCHIVÉ, source 2.2.17 qualifiée.
Projection anticipée prouvée sur OpenCode isolé ;332 tests uniques réussis. Livraison distincte.

## Shell sans accès SCM 2.2.16

[document-approved-shell-retirement](openspec/changes/archive/2026-11-03-document-approved-shell-retirement/), code non attribué : ARCHIVÉ, source2.2.16qualifiée.
Composition conditionnelle documentée ;298cas uniques réussis. Livraison distincte.

## Documentation de reprise SCM 2.2.15

[document-approved-held-retirement](openspec/changes/archive/2026-11-03-document-approved-held-retirement/), code non attribué : ARCHIVÉ, source 2.2.15 qualifiée.
Retrait autonome documenté, moteur conservé ;298cas uniques réussis.
Procédure PA01 déjà confirmée sous2.2.14 ; livraison2.2.15distincte.

## Garde de handoff SCM 2.2.14

[guard-persisted-transitions-during-session-handoff](openspec/changes/archive/2026-11-03-guard-persisted-transitions-during-session-handoff/), code non attribué : ARCHIVÉ, source 2.2.14 qualifiée.
Transitions persistées opposables ; 367 cas uniques réussis. Publication/activation distinctes.

## Changement de session SCM 2.2.13

[handoff-pilot-session-with-protected-history](openspec/changes/archive/2026-11-03-handoff-pilot-session-with-protected-history/), code non attribué : ARCHIVÉ, source 2.2.13 qualifiée.
Même RUN/job/change/checkpoint ; 461 cas uniques réussis, historique protégé.
Publication et activation distinctes.

## Correctif SCM courant2.2.12

[withdraw-rejected-unissued-native-edit](openspec/changes/archive/2026-11-03-withdraw-rejected-unissued-native-edit/), code non attribué :ARCHIVÉ, source2.2.12 qualifiée.
Retrait borné après refus natif edit ;aucun SID ou lease modifié.
266Node,94Python,1natif :361cas ;OpenSpec20/20puis19/19. Activation séparée.

## Clarification documentaire authentification

[clarify-authenticated-opencode-access](openspec/changes/archive/2026-11-03-clarify-authenticated-opencode-access/), code non attribué :ARCHIVÉ.
GET401 sans authentification versus client local ;base2.2.11 inchangée.
37tests etOpenSpec20/20puis19/19 ;publication/CABU séparés.

## Cadrage SCM courant2.2.11

[clarify-incident-triage-and-feedback](openspec/changes/archive/2026-11-03-clarify-incident-triage-and-feedback/), code non attribué :ARCHIVÉ, source2.2.11 qualifiée.
Qualification/capitalisation canonique des faux positifs ;aucune garde modifiée.
236Node et94Python :330cas ;OpenSpec20/20puis19/19. Activation séparée.

## Correctif SCM courant2.2.10

[journal-rejection-of-multipart-shell-permissions](openspec/changes/archive/2026-11-03-journal-rejection-of-multipart-shell-permissions/), code non attribué :ARCHIVÉ, source2.2.10 qualifiée.
Rejet shell journalisé, garde once inchangée.236Node,94Python,1natif :331cas ;
OpenSpec20/20puis19/19. Publication et activation attestées séparément.

## Correctif SCM courant2.2.9

[enforce-private-runtime-creation-modes](openspec/changes/archive/2026-11-03-enforce-private-runtime-creation-modes/), code non attribué :ARCHIVÉ, source2.2.9 qualifiée.
Objet restauré conservé après renotification ;créations privées0600 et verrou
projet0775.154Node,94Python,1natif :249cas qualifiés ;OpenSpec20/20puis19/19.
Publication, activation et reprise métier sont attestées séparément.

## Correctif SCM courant2.2.8

[read-large-legacy-registry-for-private-migration](openspec/changes/archive/2026-11-03-read-large-legacy-registry-for-private-migration/), code non attribué :ARCHIVÉ, source2.2.8 qualifiée.
Registre réel lu à la borne runtime64Mio après refus sûr avant coupure.
153Node,94Python,1natif :248réussites ;OpenSpec20/20puis19/19.
Publication, activation et reprise métier restent séparées.


## Correctif SCM courant2.2.7

[correlate-completed-mcp-call-with-outer-error](openspec/changes/archive/2026-11-03-correlate-completed-mcp-call-with-outer-error/), code non attribué : ARCHIVÉ, source2.2.7 qualifiée.
Admission transitoire et états privés hors projet compatibles0775.
937cas Node uniques qualifiés,94Python,1natif ;31ignorés. Une dernière
fixture en timeout passe isolément ; pas de passe globale entièrement verte.
OpenSpec20/20avant puis19/19après. Publication et activation séparées.


## Correctif SCM courant2.2.6

[reuse-closed-validation-review-evidence](openspec/changes/archive/2026-11-03-reuse-closed-validation-review-evidence/), code non attribué : ARCHIVÉ, source2.2.6 qualifiée.
Réemploi des revues closes et retrait avant émission, sans effet ni once
inventés. Qualification :920Node,93Python,1natif,1014réussites ;31ignorés.
Index final15/15 ; OpenSpec20/20avant puis19/19après archive. Activation séparée.


## Correctif SCM courant 2.2.5

[restore-proven-validation-boundaries](openspec/changes/archive/2026-11-03-restore-proven-validation-boundaries/), code non attribué : ARCHIVÉ, source 2.2.5 qualifiée.
Deux frontières : PENDING perdu par le contexte et terminal de lecture sans
preuve once. Actions propriétaires bornées ; aucun rejeu ou résultat natif
inventé. Qualification finale : 904 Node, 93 Python et 1 native, 998 réussites ;
31 ignorés ; OpenSpec strict 20/20 avant puis 19/19 après archive. Publication
et activation distinctes.

## Correctif autonome courant 2.2.4

[fix-autonomous-scoped-recovery](openspec/changes/archive/2026-11-03-fix-autonomous-scoped-recovery/),
code non attribué : ARCHIVÉ, source 2.2.4 qualifiée. Autorité de l’orchestrateur dans
le change, reçus de refus natifs, diagnostic filtré, revue de validation non
consommée, réconciliation bornée d’un port et extension additive disjointe.
Qualification finale : Node 884/915, 31 ignorés, zéro échec ; Python 93/93 ;
natif 1/1, soit 978 réussites exécutées. OpenSpec strict avant archive 20/20.
Précontrôles réels sans mutation : revue PA01 structurellement admissible ;
instance Vite antérieure retrouvée dans un reçu CABU de même contexte.
Aucune activation 2.2.4 ni clôture métier des deux RUN revendiquée ici.


## Correctif CABU courant 2.2.3

[fix-cabu-stopped-controller-status](openspec/changes/archive/2026-11-02-fix-cabu-stopped-controller-status/),
code non attribué : ARCHIVÉ, source 2.2.3 qualifiée. CABU ciblé 87/87 ; 830 cas
Node uniques validés après reprise isolée d’un démarrage fixture, 31 ignorés ;
Python 93/93 ; natif 1/1. MainPID=0 confirme inactive ou failed ; adoption
certifiée toujours obligatoire. Publication et activation distinctes. Le cas
PA01 demeure protégé sur deux erreurs natives aborted. Attribution ACL ultérieure.


## Correctif CABU courant 2.2.2

[fix-cabu-authority-shutdown](openspec/changes/archive/2026-11-02-fix-cabu-authority-shutdown/),
code non attribué : ARCHIVÉ, source 2.2.2 qualifiée (Node 829/860, 31 ignorés ;
Python 93/93 ; natif 1/1). Arrêt systemd préservant le helper flock et relecture
adaptative. Deux CABU 2.2.1 ont été rétablis après transfert non scellé ;
publication et activation 2.2.2 restent distinctes. PA01 reste protégé sur deux
erreurs natives aborted, sans preuve terminale qualifiée. Attribution ACL ultérieure.


## Correctif courant CAB 2.2.1

`reconcile-approved-native-cancellation`, code non attribué : correctif SCM
sur la validation PREPARED approuvée non consommée et le bootstrap versionné.
Dépendance vérifiée : CAB 2.2.0 actif, opération PA01 observée PREPARED sans
native ni accès au 2 novembre 2026. Qualification source réussie : Node 827/858, 31 ignorés, Python 93/93, natif 1/1.
Publication et activation distinctes ; voir [tâches](openspec/changes/archive/2026-11-02-reconcile-approved-native-cancellation/tasks.md).


## Suivi ciblé SCM — CAB 2.2.0, 2 novembre 2026

Le change archivé [track-background-shell-lifecycle](openspec/changes/archive/2026-11-02-track-background-shell-lifecycle/proposal.md)
est élargi au programme autorisé CAB 2.2.0 : protocole modulaire, continuité,
shells durables, récupération, CABU court et efficacité. **Code non attribué**,
attribution ACL ultérieure. Les [tâches](openspec/changes/archive/2026-11-02-track-background-shell-lifecycle/tasks.md)
conservent leurs identifiants initiaux et décrivent les dépendances internes.
La qualification locale est consignée dans [VALIDATION.md](openspec/changes/archive/2026-11-02-track-background-shell-lifecycle/VALIDATION.md) :
819 tests Node réussis, 93 Python, campagne native à deux RUN et 17 validations
strictes. La migration des 18 renvois prompts est réalisée sur accord explicite, et
le protocole local est retiré. L’archive et la synchronisation des spécifications
sont vérifiées ; statistiques et publication SCM terminent la livraison. Ces preuves ne déclarent aucune activation 2.2.0. Observation ciblée : 147 dossiers
d’archives et aucun change actif. Les totaux historiques ci-dessous restent des
relevés datés et ne constituent pas un inventaire global actualisé.

```mermaid
flowchart LR
    CAB220["track-background-shell-lifecycle · CAB 2.2.0<br/>code non attribué · ARCHIVÉ, publication en cours"]
    CONT["Continuité durable"] --> CONTRAT["Contrat 2.2.0"]
    UPDATE["CABU court"] --> CONT
    RECOVER["Récupération et ressources"] --> CONT
    CAB220 --> UPDATE
    CAB220 --> RECOVER
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class CAB220 provisional
```

Actualisation SCM du 28 octobre 2026 : **76 changes archivés, 0 change actif**, **618/618 tâches cochées**. Attribution ACL du 28 octobre 2026, plan CAB-ACL-R5 : SUP10 pour la fermeture technique CAB ; 76 correspondances vérifiées, dont les 75 codes antérieurs conservés. MAI11 conserve son attribution rétrospective CAB-ACL-R4. Le suivi de CT14, correctif 2.1.5 archivé avec six tâches validées, est consigné ci-dessous ; les relevés ACL antérieurs restent historiques.

Actualisation SCM du 2 novembre 2026 : OpenSpec dénombre **134 archives et 0 change actif** ; la cartographie documente 76 entrées archivées codées et trente et une archives sans code : [retire-lowercase-cab-command](openspec/changes/archive/2026-10-31-retire-lowercase-cab-command/), [add-monitor-bootstrap-identity](openspec/changes/archive/2026-10-31-add-monitor-bootstrap-identity/), [discard-released-access-tokens](openspec/changes/archive/2026-10-31-discard-released-access-tokens/), [reconcile-native-completion-after-terminal-sse](openspec/changes/archive/2026-11-01-reconcile-native-completion-after-terminal-sse/), [require-native-recovery-preflight](openspec/changes/archive/2026-11-01-require-native-recovery-preflight/), [enforce-recovery-preflight-discovery](openspec/changes/archive/2026-11-01-enforce-recovery-preflight-discovery/), [normalize-literal-request-validation-codemode](openspec/changes/archive/2026-11-01-normalize-literal-request-validation-codemode/), [redact-test-reservation-tokens-from-reads](openspec/changes/archive/2026-11-01-redact-test-reservation-tokens-from-reads/) et [formalize-idempotent-test-reservation-recovery](openspec/changes/archive/2026-11-01-formalize-idempotent-test-reservation-recovery/) et [reconcile-rejected-operations-for-unused-test-leases](openspec/changes/archive/2026-11-01-reconcile-rejected-operations-for-unused-test-leases/) et [prove-unused-test-lease-after-history-compaction](openspec/changes/archive/2026-11-01-prove-unused-test-lease-after-history-compaction/), [recover-authorized-failed-mcp-receipt](openspec/changes/archive/2026-11-01-recover-authorized-failed-mcp-receipt/), [close-deterministic-pre-admission-refusals](openspec/changes/archive/2026-11-01-close-deterministic-pre-admission-refusals/), [read-only-opencode-fs-fallback](openspec/changes/archive/2026-11-01-read-only-opencode-fs-fallback/), [allow-no-effect-release-after-native-edit-failure](openspec/changes/archive/2026-11-01-allow-no-effect-release-after-native-edit-failure/), [correlate-native-codemode-validation-failures](openspec/changes/archive/2026-11-01-correlate-native-codemode-validation-failures/), [correlate-completed-raw-codemode-validation](openspec/changes/archive/2026-11-02-correlate-completed-raw-codemode-validation/), [align-native-codemode-recovery-fixture](openspec/changes/archive/2026-11-02-align-native-codemode-recovery-fixture/), [route-cab-mcp-calls-through-codemode-execute](openspec/changes/archive/2026-11-02-route-cab-mcp-calls-through-codemode-execute/), [advertise-cab-codemode-routing-instructions](openspec/changes/archive/2026-11-02-advertise-cab-codemode-routing-instructions/), [reconcile-terminal-native-operations](openspec/changes/archive/2026-11-02-reconcile-terminal-native-operations/), [correlate-running-codemode-validation](openspec/changes/archive/2026-11-02-correlate-running-codemode-validation/), [reconcile-running-codemode-validation](openspec/changes/archive/2026-11-02-reconcile-running-codemode-validation/). Les changes 2.1.39 précédents sont publiés ; le change de reprise sûre 2.1.40 est lui aussi publié et activé par CABU. Le change 2.1.41 de récupération des opérations rejetées est publié et CABU a terminé ; contrôleur, superviseur, monitor et broker servent 2.1.41. Le change 2.1.42 de preuve ledger-only après compaction est archivé en 8/8 tâches, publié sur main et activé par CABU ; les versions des quatre composants et les trois services actifs sont vérifiés. Le change 2.1.44 de récupération autorisée d’un reçu MCP failed est archivé en 10/10 tâches, publié et activé par CABU. Le change 2.1.45 de clôture des refus déterministes avant admission est archivé en 9/9 tâches, publié et activé par CABU ; l’approval 03 est `NOT_ADMITTED` sans décision. Le change 2.1.52 de restitution NO_EFFECT après erreur native est archivé en 11/11 tâches, publié et activé par CABU ; C12 a confirmé RELEASED/NO_EFFECT sans replay. Validation complète 2.1.54 : Node 708/739 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 17/17 et archives 118/118. Le change 2.1.54 de corrélation CodeMode native est archivé ; sa limite sur les wrappers dynamiques bruts est suivie par le change `correlate-raw-codemode-mcp-failures`, archivé après qualification de la version source 2.1.56. Le change 2.1.50 de lecture native read-only OpenCode est archivé en 11/11 tâches, publié et activé par CABU ; les lectures natives `list` et `read` sont qualifiées. Node passe 698/729 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et validation stricte des archives 117/117. Le graphe et le registre détaillé couvrent 89 des 119 dossiers observés ; 30 archives restent à réconcilier. Aucun total global de tâches n’est revendiqué. Les 76 codes attestés demeurent inchangés. Exécuter ultérieurement ACL pour réconcilier la cartographie et le registre ; aucune reconstruction globale n’est faite ici. Archive sans code de lot attribué : [fix-native-permission-reply-location-scope](openspec/changes/archive/2026-11-02-fix-native-permission-reply-location-scope/), « Corriger le scope de location des réponses de permission native », ARCHIVÉ, 5/5 tâches ; test client V2 isolé 56/56, Node.js 714/745 (0 échec, 31 ignorés) avant ajout du test négatif final, Python 87/87, OpenSpec strict 17/17 avant archive et 16/16 après, archives strictes 125/125, OpenCode 2.2 isolé 1/1 ; source 2.1.61 qualifiée, CABU et activation vérifiés. Archive sans code de lot attribué : [expose-safe-run-native-operation-state](openspec/changes/archive/2026-11-02-expose-safe-run-native-operation-state/), « Exposer l’état durable d’une opération native par RUN », ARCHIVÉ, 5/5 tâches ; registry 47/47, route HTTP 1/1, distribution 33/33, Node.js 716/747 (31 ignorés, 0 échec) à concurrence 2, Python 87/87, OpenSpec strict 17/17 avant archive, archives strictes 126/126 ; source 2.1.62 qualifiée, CABU/activation distincts.

Archive sans code de lot attribué : [bind-native-requestid-in-literal-codemode-validation](openspec/changes/archive/2026-11-02-bind-native-requestid-in-literal-codemode-validation/), « Lier le requestId Code Mode aux métadonnées natives », ARCHIVÉ, 9/9 tâches ; Node 739/770 (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, validation des archives 130/130 ; source 2.1.66 qualifiée, publication et CABU en cours séparément ; attribution ACL ultérieure.
Archive sans code de lot attribué : [reconcile-persisted-native-rejections](openspec/changes/archive/2026-11-02-reconcile-persisted-native-rejections/), « Réconcilier les rejets natifs persistés après échec de notification », ARCHIVÉ, 6/6 tâches ; Node.js 741/772 (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 131/131 ; source 2.1.67 qualifiée, publication et CABU à vérifier séparément.
Archive sans code de lot attribué : [forward-recover-cabu-after-controller-rollback-failure](openspec/changes/archive/2026-11-02-forward-recover-cabu-after-controller-rollback-failure/), « Reprendre CABU en avant après rollback contrôleur incomplet », ARCHIVÉ, 8/8 tâches ; Node.js 745/776 (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 132/132 ; source 2.1.68 qualifiée, publication et CABU à vérifier séparément.
Archive sans code de lot attribué : [preserve-conflicting-restored-accesses](openspec/changes/archive/2026-11-02-preserve-conflicting-restored-accesses/), « Préserver les accès restaurés qui se chevauchent », ARCHIVÉ, 6/6 tâches ; Node.js 746/777 (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 133/133 ; source 2.1.69 qualifiée, publication et CABU à vérifier séparément.
Archive sans code de lot attribué : [continue-cabu-forward-recovery-after-disconnect](openspec/changes/archive/2026-11-02-continue-cabu-forward-recovery-after-disconnect/), « Continuer une reprise CABU après déconnexion confirmée », ARCHIVÉ, 6/6 tâches ; Node.js 747/778 (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 134/134 ; source 2.1.70 qualifiée, publication et CABU à vérifier séparément.
Archive sans code de lot attribué : [restore-approved-native-operations](openspec/changes/archive/2026-11-02-restore-approved-native-operations/), « Restaurer sûrement les opérations natives approuvées », ARCHIVÉ, 7/7 tâches ; Node.js 723/754 réussis (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 127/127 ; source 2.1.63 qualifiée, CABU/activation distincts.

Archive sans code de lot attribué : [reconcile-terminal-native-operations](openspec/changes/archive/2026-11-02-reconcile-terminal-native-operations/), « Réconcilier les fins natives terminales sans élargir le gel », ARCHIVÉ, 7/7 tâches ; Node.js 728/759 (31 ignorés, 0 échec), Python 87/87, compilation Python réussie, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 128/128 ; source 2.1.64 qualifiée, publication et CABU/activation distincts.

Archive sans code de lot attribué : [correlate-running-codemode-validation](openspec/changes/archive/2026-11-02-correlate-running-codemode-validation/), « Corrélation de request_validation Code Mode en cours », ARCHIVÉ, 6/6 tâches ; Node.js 735/766 (31 ignorés, 0 échec), Python 87/87, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 129/129 ; source 2.1.65 publiée et activée via CABU ; les quatre composants ont été vérifiés.

Archive sans code de lot attribué : [reconcile-running-codemode-validation](openspec/changes/archive/2026-11-02-reconcile-running-codemode-validation/), « Corrélation de request_validation Code Mode en cours », ARCHIVÉ, 6/6 tâches ; Node.js 735/766 (31 ignorés, 0 échec), Python 87/87, compilation Python réussie, OpenSpec strict 17/17 avant archive, 16/16 après archive, archives strictes 129/129 ; source 2.1.65 publiée et activée via CABU ; les quatre composants ont été vérifiés.

Archive sans code de lot attribué : [correlate-raw-codemode-mcp-failures](openspec/changes/archive/2026-11-01-correlate-raw-codemode-mcp-failures/), « Corrélation des erreurs MCP CodeMode brutes », **ARCHIVÉ**, 6/6 tâches ; Node.js 710/741 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 120/120 ; source 2.1.56 qualifiée.

Archive sans code de lot attribué : [align-native-codemode-recovery-fixture](openspec/changes/archive/2026-11-02-align-native-codemode-recovery-fixture/), « Prévol natif du fixture CodeMode de reprise », **ARCHIVÉ**, 4/4 tâches ; Node.js 710/741 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 121/121 ; source 2.1.57 qualifiée.

Archive sans code de lot attribué : [route-cab-mcp-calls-through-codemode-execute](openspec/changes/archive/2026-11-02-route-cab-mcp-calls-through-codemode-execute/), « Routage des méthodes MCP CAB via Code Mode », **ARCHIVÉ**, 5/5 tâches ; Node.js 713/744 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 123/123 ; source 2.1.59 qualifiée.

Archive sans code de lot attribué : [advertise-cab-codemode-routing-instructions](openspec/changes/archive/2026-11-02-advertise-cab-codemode-routing-instructions/), « Instructions MCP persistantes pour Code Mode », **ARCHIVÉ**, 5/5 tâches ; Node.js 713/744 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 124/124 ; source 2.1.60 qualifiée.

Archive sans code de lot attribué : [correlate-completed-raw-codemode-validation](openspec/changes/archive/2026-11-02-correlate-completed-raw-codemode-validation/), « Corrélation des CodeMode bruts terminés », **ARCHIVÉ**, 7/7 tâches ; Node.js 713/744 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 122/122 ; source 2.1.58 qualifiée.

Archive sans code de lot attribué : [route-cab-mcp-calls-through-codemode-execute](openspec/changes/archive/2026-11-02-route-cab-mcp-calls-through-codemode-execute/), « Routage des méthodes MCP CAB via Code Mode », **ARCHIVÉ**, 5/5 tâches ; Node.js 713/744 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 123/123 ; source 2.1.59 qualifiée.

Archive sans code de lot attribué : [advertise-cab-codemode-routing-instructions](openspec/changes/archive/2026-11-02-advertise-cab-codemode-routing-instructions/), « Instructions MCP persistantes pour Code Mode », **ARCHIVÉ**, 5/5 tâches ; Node.js 713/744 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 124/124 ; source 2.1.60 qualifiée.

## 1. Périmètre et fraîcheur

Relevé et application : **28 octobre 2026, Europe/Paris**. Plan **CAB-ACL-R1**, validé explicitement par le développeur pour les 72 annotations, le registre et cette cartographie. Le document était un squelette limité à son titre ; le registre était absent.

**Faits du relevé ACL vérifiés par lecture locale :** aucun change actif ; 72 dossiers d’archive distincts ; 72 codes uniques, dont L1 et L2 historiques et 70 attributions rétrospectives ; 597 cases cochées sur 597. Chaque archive possède une proposition, des tâches et des spécifications. Aucun BLOCKER.md ou BLOCKERS.md trouvé dans le périmètre. Aucun lien symbolique ni identifiant technique dupliqué trouvé dans les dossiers examinés.

Sources de cadrage : [AGENTS.md](AGENTS.md), [PROJECT.md](PROJECT.md), [TECHNICAL.md](TECHNICAL.md), [BUILD.md](BUILD.md), [DEVOPS.md](DEVOPS.md), [configuration OpenSpec](openspec/config.yaml), [registre des codes](openspec/BATCH_CODES.md), propositions, tâches et qualifications liées ci-dessous. Les relations explicites sont des faits documentés ; la présence des artefacts et les ratios sont des faits vérifiés le 28 octobre 2026.

Cette synthèse reste subordonnée aux sources de vérité et aux preuves applicables. Les contrôles d’ACL sont documentaires. Les validations fonctionnelles historiques ne sont pas réexécutées. Aucun service, état privé, secret, autre projet ou réseau n’est consulté. Livraison et activation actuelles restent **NON VÉRIFIÉES par ACL** pour chaque entrée, même si des documents historiques rapportent des opérations antérieures.

## 2. Vue d’ensemble

**A → B signifie : A dépend de B.** Les regroupements expriment une appartenance, jamais une dépendance. Les ensembles sont justifiés par les composants des cadrages et les capacités de chaque proposition, pas par le seul préfixe. Les sept ensembles de cette vue sont développés en section 3, sans omission de lot.

```mermaid
flowchart TB
    E1["Broker<br/>BR01, BR02, BR03"]
    E2["Contrôle et supervision<br/>CT01, CT02, CT03, CT04, CT05, SUP01, CT06, CT07, SUP02, SUP03, SUP04, SUP05, CT08, SUP06, SUP07, CT09, SUP08, CT10, SUP09, CT11, CT12, L1, CT13, CT14, SUP10"]
    E3["Coordination<br/>CO01, CO02, CO03, CO04, CO05"]
    E4["Observation et statistiques<br/>STA01, STA02, OBS01, STA03, OBS02, OBS03, OBS04, STA04, OBS05, OBS06, OBS07, OBS08, OBS09"]
    E5["Modèles<br/>MOD01, MOD02, MOD03, MOD04, MOD05"]
    E6["Maintenance et distribution<br/>DIS01, DIS02, DIS03, DIS04, DIS05, DIS06, MAI01, MAI02, MAI03, MAI04, MAI05, L2, MAI06, DIS07, DIS08, MAI07, MAI08, DIS09, MAI09, MAI10, MAI11"]
    E7["Cohérence documentaire<br/>SPE01, SPE02, SPE03, SPE04"]
```

La seule lecture du classement ne démontre ni succession chronologique ni effet de déblocage. Les dépendances établies et leurs conditions figurent en section 5.

## 3. Vues détaillées

Le graphe ci-dessous représente les 76 changes **ARCHIVÉS avec code attribué** déjà cartographiés, dont CT14, MAI11 et SUP10. Les cinq archives sans code sont répertoriées séparément en section 4. Le contrôle OpenSpec dénombre 107 dossiers d’archive ; la cartographie détaillée reste partielle dans l’attente d’ACL. Le suivi documentaire reste séparé des preuves opérationnelles. Les titres complets, identifiants techniques et sources figurent en section 4. Les intitulés génériques historiques Proposal et Proposition sont conservés dans les propositions ; les libellés courts des nœuds explicitent leur objet à partir de leurs artefacts.

### 3.1 Broker

Rattachement documenté dans les propositions et capacités : `approval-persistence`, `codex-integration-distribution`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    BR01["BR01 — Indexer le journal pendant la récupération après crash<br/>ARCHIVÉ"]
    BR02["BR02 — Indexer le journal pendant la liste des approbations<br/>ARCHIVÉ"]
    BR03["BR03 — Réinitialiser l’état CAB avant une nouvelle session<br/>ARCHIVÉ"]
```

### 3.2 Contrôle et supervision

Rattachement documenté dans les propositions et capacités : `approval-workflow`, `controller-transport`, `supervision-remediation`, `codex-integration-distribution`, `persistent-job-supervision`, `archive-session-statistics`, `concurrent-run-coordination`, `native-session-statistics`, `approval-persistence`, `active-component-update`, `opencode-v2-transport`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    CT01["CT01 — Corriger la corrélation des décisions par requestId<br/>ARCHIVÉ"]
    CT02["CT02 — Ajouter le mode de décision manuelle CAB<br/>ARCHIVÉ"]
    CT03["CT03 — Accepter un workspace générique pour le contrôleur<br/>ARCHIVÉ"]
    CT04["CT04 — Corriger la corrélation des commandes natives<br/>ARCHIVÉ"]
    CT05["CT05 — add pending approval controller reminders<br/>ARCHIVÉ"]
    SUP01["SUP01 — add persistent job supervisor<br/>ARCHIVÉ"]
    CT06["CT06 — Valider de bout en bout la corrélation requestId<br/>ARCHIVÉ"]
    CT07["CT07 — Préserver la décision manuelle pendant les rappels<br/>ARCHIVÉ"]
    SUP02["SUP02 — fix cab session recovery<br/>ARCHIVÉ"]
    SUP03["SUP03 — Autoriser la réinitialisation après récupération échouée<br/>ARCHIVÉ"]
    SUP04["SUP04 — Corriger la récupération des prévols automatiques<br/>ARCHIVÉ"]
    SUP05["SUP05 — Corriger le gate terminal et le périmètre de supervision<br/>ARCHIVÉ"]
    CT08["CT08 — Traiter explicitement les erreurs de restauration du job<br/>ARCHIVÉ"]
    SUP06["SUP06 — Conserver la session après un prévol de récupération divergent<br/>ARCHIVÉ"]
    SUP07["SUP07 — Définir les cadences de l’orchestration CAB<br/>ARCHIVÉ"]
    CT09["CT09 — add terminal gate<br/>ARCHIVÉ"]
    SUP08["SUP08 — Compléter le statut public du superviseur<br/>ARCHIVÉ"]
    CT10["CT10 — Refuser les contrats de job restaurés invalides<br/>ARCHIVÉ"]
    SUP09["SUP09 — Autoriser le retry réconcilié après timeout MCP<br/>ARCHIVÉ"]
    SUP10["SUP10 — Fermeture propre liée à OpenCode<br/>ARCHIVÉ"]
    CT11["CT11 — Prévenir les exécutions natives sans permission CAB<br/>ARCHIVÉ"]
    CT12["CT12 — Limite configurable des commandes du contrôleur CAB<br/>ARCHIVÉ"]
    L1["L1 — Corriger l’admission des validations orphelines<br/>ARCHIVÉ"]
    CT13["CT13 — Migration exclusive vers OpenCode V2<br/>ARCHIVÉ"]
    CT14["CT14 — Pagination et prévol natifs<br/>ARCHIVÉ"]
    RESTORE["restore-approved-native-operations — code non attribué<br/>ARCHIVÉ · 2.1.63"]
    TERMINAL["reconcile-terminal-native-operations — code non attribué<br/>ARCHIVÉ · 2.1.64"]
    CODEMODE["correlate-running-codemode-validation — code non attribué<br/>ARCHIVÉ · 2.1.65"]
    CODERUN["reconcile-running-codemode-validation — code non attribué<br/>ARCHIVÉ · 2.1.65"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class RESTORE,TERMINAL,CODEMODE,CODERUN provisional
```

### 3.3 Coordination

Rattachement documenté dans les propositions et capacités : `approval-persistence`, `approval-workflow`, `archive-session-statistics`, `codex-integration-distribution`, `concurrent-run-coordination`, `controller-transport`, `persistent-job-supervision`, `supervision-remediation`, `native-session-statistics`, `active-component-update`, `coding-model-policy`, `local-web-monitor`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    CO01["CO01 — Prendre en charge les RUN CISMP concurrents<br/>ARCHIVÉ"]
    CO02["CO02 — Réduire l'exclusion d'intégration — premier lot validé<br/>ARCHIVÉ"]
    CO03["CO03 — CAB 1.3.0 — coordination atomique par ressource<br/>ARCHIVÉ"]
    CO04["CO04 — Reprise d'un RUN après arrêt et libération<br/>ARCHIVÉ"]
    CO05["CO05 — CAB 1.10.0 — ressources de test et rafraîchissement du moniteur<br/>ARCHIVÉ"]
```

### 3.4 Observation et statistiques

Rattachement documenté dans les propositions et capacités : `archive-session-statistics`, `codex-integration-distribution`, `concurrent-run-coordination`, `native-session-statistics`, `controller-transport`, `local-web-monitor`, `monitor-management`, `persistent-job-supervision`, `web-statistics-retention`, `active-component-update`, `coding-model-policy`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    STA01["STA01 — Ajouter les statistiques d’archivage CAB<br/>ARCHIVÉ"]
    STA02["STA02 — Statistiques natives et réduction des attentes CAB<br/>ARCHIVÉ"]
    OBS01["OBS01 — Ajouter le résumé des RUN à cab status<br/>ARCHIVÉ"]
    STA03["STA03 — Intégrer les statistiques d’observation<br/>ARCHIVÉ"]
    OBS02["OBS02 — Supervision web locale CAB<br/>ARCHIVÉ"]
    OBS03["OBS03 — Gestion locale du moniteur CAB 1.7.0<br/>ARCHIVÉ"]
    OBS04["OBS04 — Étapes du RUN et versions observées<br/>ARCHIVÉ"]
    STA04["STA04 — Statistiques web et purge des historiques CAB 1.6.0<br/>ARCHIVÉ"]
    OBS05["OBS05 — Préparer le moniteur avant les prévols<br/>ARCHIVÉ"]
    OBS06["OBS06 — Démarrage du monitoring par /cab start<br/>ARCHIVÉ"]
    OBS07["OBS07 — CAB Monitor : vue manuelle persistante, en-tête et classement<br/>ARCHIVÉ"]
    OBS08["OBS08 — Colonne codes de lot du moniteur — CAB 2.1.2<br/>ARCHIVÉ"]
    OBS09["OBS09 — Codes historiques du moniteur<br/>ARCHIVÉ"]
```

### 3.5 Modèles

Rattachement documenté dans les propositions et capacités : `codex-integration-distribution`, `active-component-update`, `coding-model-policy`, `concurrent-run-coordination`, `native-session-statistics`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    MOD01["MOD01 — Ajouter le prévol du modèle OpenCode<br/>ARCHIVÉ"]
    MOD02["MOD02 — Budget de lecture fournisseur défini par la session<br/>ARCHIVÉ"]
    MOD03["MOD03 — Raccord PLLM, fournisseur natif et variante OpenCode<br/>ARCHIVÉ"]
    MOD04["MOD04 — Utiliser medium comme raisonnement automatique par défaut<br/>ARCHIVÉ"]
    MOD05["MOD05 — Compatibilité PLLM 2/6 et 3/7 — CAB 2.1.4<br/>ARCHIVÉ"]
```

### 3.6 Maintenance et distribution

Rattachement documenté dans les propositions et capacités : `codex-integration-distribution`, `active-component-update`, `concurrent-run-coordination`, `native-session-statistics`, `coding-model-policy`, `controller-transport`, `opencode-v2-transport`, `archive-session-statistics`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    DIS01["DIS01 — Corriger la traçabilité de l’arborescence du plugin<br/>ARCHIVÉ"]
    DIS02["DIS02 — Ajouter la commande de mise à jour du plugin CAB<br/>ARCHIVÉ"]
    DIS03["DIS03 — Actualiser la commande CAB du profil Codex<br/>ARCHIVÉ"]
    DIS04["DIS04 — Résumer les versions après mise à jour CAB<br/>ARCHIVÉ"]
    DIS05["DIS05 — Alignement des briques CAB sur 1.1.0<br/>ARCHIVÉ"]
    DIS06["DIS06 — Aligner les briques CAB sur 1.2.0<br/>ARCHIVÉ"]
    MAI01["MAI01 — Mise à jour contrôlée des briques CAB actives<br/>ARCHIVÉ"]
    MAI02["MAI02 — Reconnaissance du broker créé depuis un thread OpenCode<br/>ARCHIVÉ"]
    MAI03["MAI03 — Compatibilité historique et récupération en avant 1.10.1<br/>ARCHIVÉ"]
    MAI04["MAI04 — CAB 1.10.1 — lectures bornées du registre de maintenance<br/>ARCHIVÉ"]
    MAI05["MAI05 — Maintenance reuse-readonly 1.9.0 vers 1.10.0<br/>ARCHIVÉ"]
    L2["L2 — Maintenir le contrôleur pendant une récupération gelée<br/>ARCHIVÉ"]
    MAI06["MAI06 — Réutiliser le broker externe en lecture seule<br/>ARCHIVÉ"]
    DIS07["DIS07 — Ajouter les commandes canoniques CAB et CABU<br/>ARCHIVÉ"]
    DIS08["DIS08 — add cabu skill plugin command<br/>ARCHIVÉ"]
    MAI07["MAI07 — Forcer la mise à jour CABU et aligner les briques en 1.10.9<br/>ARCHIVÉ"]
    MAI08["MAI08 — CAB 1.10.7 — propriétaires et demande orpheline en pause<br/>ARCHIVÉ"]
    DIS09["DIS09 — Aligner les identités publiques CAB sur 2.1.1<br/>ARCHIVÉ"]
    MAI09["MAI09 — Fiabiliser la récupération runtime et accélérer CABU<br/>ARCHIVÉ"]
    MAI10["MAI10 — Fiabiliser la mise à jour CAB 2.1.3<br/>ARCHIVÉ"]
    MAI11["MAI11 — Qualification historique 1.7.1 vers 2.1.5<br/>ARCHIVÉ"]
```

### 3.7 Cohérence documentaire

Rattachement documenté dans les propositions et capacités : `approval-persistence`, `approval-workflow`, `codex-integration-distribution`, `controller-transport`, `supervision-remediation`, `archive-session-statistics`, `persistent-job-supervision`. Une capacité transverse ne crée pas de dépendance entre les lots.

```mermaid
flowchart TB
    SPE01["SPE01 — Établir la cohérence du projet CAB<br/>ARCHIVÉ"]
    SPE02["SPE02 — Clarifier la cohérence des spécifications CAB<br/>ARCHIVÉ"]
    SPE03["SPE03 — Réconcilier les deltas OpenSpec CAB actifs<br/>ARCHIVÉ"]
    SPE04["SPE04 — Réconcilier la politique d’attente PLLM<br/>ARCHIVÉ"]
```

## 4. Registre des lots et changes



Archive sans code de lot attribué : [correlate-raw-codemode-mcp-failures](openspec/changes/archive/2026-11-01-correlate-raw-codemode-mcp-failures/), « Corrélation des erreurs MCP CodeMode brutes », **ARCHIVÉ**, 6/6 tâches ; Node.js 710/741 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 16/16 et archives strictes 120/120 ; source 2.1.56 qualifiée.

Archive sans code de lot attribué : [correlate-native-codemode-validation-failures](openspec/changes/archive/2026-11-01-correlate-native-codemode-validation-failures/), « Corrélation des erreurs natives CodeMode », **ARCHIVÉ**, 10/10 tâches ; Node.js 708/739 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 17/17 et archives strictes 119/119 ; CAB/CABU 2.1.54 publiés, CABU terminé.

Archive sans code de lot attribué : [allow-no-effect-release-after-native-edit-failure](openspec/changes/archive/2026-11-01-allow-no-effect-release-after-native-edit-failure/), « Libération sans effet après échec natif », **ARCHIVÉ**, 11/11 tâches ; Node.js 706/737 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 17/17 et archives strictes 118/118 ; CAB/CABU 2.1.52 publiés, CABU terminé, restitution C12 NO_EFFECT confirmée.

Archive sans code de lot attribué : [read-only-opencode-fs-fallback](openspec/changes/archive/2026-11-01-read-only-opencode-fs-fallback/), « Exposer une lecture native OpenCode bornée au RUN pour les pilotes », **ARCHIVÉ**, 11/11 tâches ; Node.js 698/729 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 17/17 et archives strictes 117/117 ; versions 2.1.50 publiées, CABU terminé, listing et lecture native vérifiés.

Archive sans code de lot attribué : [close-deterministic-pre-admission-refusals](openspec/changes/archive/2026-11-01-close-deterministic-pre-admission-refusals/), « Fermer les refus déterministes avant admission sans décision humaine », **ARCHIVÉ**, 9/9 tâches ; Node.js 690/721 (0 échec, 31 ignorés), Python 87/87, OpenSpec strict 17/17 ; source 2.1.45 publiée et CABU terminal.

Archive sans code de lot attribué : [recover-authorized-failed-mcp-receipt](openspec/changes/archive/2026-11-01-recover-authorized-failed-mcp-receipt/), « Récupérer un reçu CABU autorisé lorsque le broker MCP est failed », **ARCHIVÉ**, 10/10 tâches ; Node.js 690/721 (0 échec, 31 ignorés), Python 83/83, OpenSpec strict 17/17 ; source 2.1.44 publiée et CABU terminal, versions des quatre briques confirmées.

Archive sans code de lot attribué : [prove-unused-test-lease-after-history-compaction](openspec/changes/archive/2026-11-01-prove-unused-test-lease-after-history-compaction/), « Preuve durable de l’absence d’effet après compaction native », **ARCHIVÉ**, 8/8 tâches ; suite JavaScript 681/712 (0 échec, 31 ignorés), Python 83/83, OpenSpec strict 17/17 et archives 114/114 ; source publiée et CABU terminal en 2.1.42.

Archive sans code de lot attribué : [reconcile-rejected-operations-for-unused-test-leases](openspec/changes/archive/2026-11-01-reconcile-rejected-operations-for-unused-test-leases/), « Réconcilier les opérations rejetées lors d’un bail de test inutilisé », **ARCHIVÉ**, 9/9 tâches ; suite JavaScript 679/710 (0 échec, 31 ignorés), Python 83/83, OpenSpec strict 17/17 et archives 113/113. Source 2.1.41 publiée et CABU terminal ; les versions des composants et services sont vérifiées.

Archive sans code de lot attribué : [add-monitor-bootstrap-identity](openspec/changes/archive/2026-10-31-add-monitor-bootstrap-identity/), « Projection d’identité minimale pour le bootstrap CAB Monitor », **ARCHIVÉ**, 5/5 tâches. Attribution ACL ultérieure ; aucune ligne ni réservation n’est ajoutée à `openspec/BATCH_CODES.md`.

Les ratios ci-dessous comptent les cases cochées du fichier tasks.md, sans assimiler une case à une validation actuelle ou à un pourcentage de réalisation fonctionnelle. Les preuves de réalisation et de validation historique sont celles rapportées par les tâches et, lorsqu’ils existent, les documents de qualification et statistiques liés. Leur présence et leur lecture ne constituent pas une réexécution.

Le contrôle OpenSpec a validé les tâches cochées dans 109 dossiers d’archive. La cartographie détaillée et le registre de codes réconcilient les 76 entrées codées et six archives sans code listées ci-dessous ; 27 archives restent à réconcilier. SUP10 est archivé avec 7/7 tâches et qualification source finale acquise ; aucune installation ni activation. CT14 est clôturé avec 6/6 tâches ; l’archivage ne vaut ni déploiement ni activation. Réalisabilité d’une nouvelle session : **sans objet pour les entrées cartographiées**. Validations, intégrations ou qualifications nouvelles nécessaires avant réutilisation : **À VÉRIFIER selon le futur périmètre**. Livraison et activation actuelles restent **NON VÉRIFIÉES par ACL**.

Archive sans code de lot attribué : [retire-lowercase-cab-command](openspec/changes/archive/2026-10-31-retire-lowercase-cab-command/), « Retirer l’alias minuscule de la commande CAB », **ARCHIVÉ**, 5/5 tâches. L’attribution reste en attente d’ACL ; aucune ligne ni réservation n’est ajoutée à `openspec/BATCH_CODES.md`.

Archive sans code de lot attribué : [discard-released-access-tokens](openspec/changes/archive/2026-10-31-discard-released-access-tokens/), « Retirer les jetons d’accès libérés », **ARCHIVÉ**, 5/5 tâches. Attribution ACL ultérieure ; aucune ligne ni réservation de code.

Archive sans code de lot attribué : [add-monitor-bootstrap-identity](openspec/changes/archive/2026-10-31-add-monitor-bootstrap-identity/), « Ajouter une identité minimale au bootstrap CAB Monitor », **ARCHIVÉ**. Attribution ACL ultérieure ; aucune ligne ni réservation de code.

Archive sans code de lot attribué : [reconcile-native-completion-after-terminal-sse](openspec/changes/archive/2026-11-01-reconcile-native-completion-after-terminal-sse/), « Réconcilier la fin native après un événement SSE terminal », **ARCHIVÉ**, 4/4 tâches ; source 2.1.36 qualifiée, activation distincte et non réalisée. Attribution ACL ultérieure ; aucune ligne ni réservation de code.

Archive sans code de lot attribué : [require-native-recovery-preflight](openspec/changes/archive/2026-11-01-require-native-recovery-preflight/), « Prévol natif obligatoire avant récupération CAB adossée à un RUN », **ARCHIVÉ**, 11 tâches source livrées ; source 2.1.37 qualifiée. L’activation CABU reste une preuve distincte ; attribution ACL ultérieure, sans code ni réservation.

Archive sans code de lot attribué : [enforce-recovery-preflight-discovery](openspec/changes/archive/2026-11-01-enforce-recovery-preflight-discovery/), « Réconciliation sûre d’une discovery héritée », **ARCHIVÉ**, 8/8 tâches ; source 2.1.38 qualifiée. L’activation CABU reste une preuve distincte ; attribution ACL ultérieure, sans code ni réservation.

Archive sans code de lot attribué : [normalize-literal-request-validation-codemode](openspec/changes/archive/2026-11-01-normalize-literal-request-validation-codemode/), « Normaliser les littéraux sûrs de `request_validation` en Code Mode », **ARCHIVÉ**, 8/8 tâches ; suite JavaScript complète 669/700 (0 échec, 31 ignorés), Python 83/83 et OpenSpec strict archives 111/111 ; source CAB 2.1.39 publiée et activée par CABU. Attribution ACL ultérieure, sans code ni réservation.

Archive sans code de lot attribué : [redact-test-reservation-tokens-from-reads](openspec/changes/archive/2026-11-01-redact-test-reservation-tokens-from-reads/), « Retirer les jetons de réservation des lectures CAB », **ARCHIVÉ**, 8/8 tâches ; la suite JavaScript complète inclut les tests GET et passe 669/700 (0 échec, 31 ignorés), Python 83/83 et OpenSpec strict archives 111/111 ; source CAB 2.1.39 publiée et activée par CABU. Attribution ACL ultérieure, sans code ni réservation.

Archive sans code de lot attribué : [formalize-idempotent-test-reservation-recovery](openspec/changes/archive/2026-11-01-formalize-idempotent-test-reservation-recovery/), « Reprise sûre d’un bail de test restauré sans jeton disponible », **ARCHIVÉ**, 8/8 tâches ; suite JavaScript complète 674/705 (0 échec, 31 ignorés), Python 83/83 et OpenSpec strict 16/16 ; source 2.1.40 publiée et activée. Attribution ACL ultérieure, sans code ni réservation.


| Code | Identifiant technique et dossier | Titre | Ensemble | État | Cases cochées / total | Sources de réalisation et validation historique |
|---|---|---|---|---|---|---|
| BR01 | [fix-crash-recovery-journal-scans](openspec/changes/archive/2026-10-03-fix-crash-recovery-journal-scans/) | Indexer le journal pendant la récupération après crash | Broker | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-03-fix-crash-recovery-journal-scans/proposal.md) ; [tâches](openspec/changes/archive/2026-10-03-fix-crash-recovery-journal-scans/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-03-fix-crash-recovery-journal-scans/STATISTICS.md) |
| BR02 | [fix-pending-list-journal-index](openspec/changes/archive/2026-10-05-fix-pending-list-journal-index/) | Indexer le journal pendant la liste des approbations | Broker | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-05-fix-pending-list-journal-index/proposal.md) ; [tâches](openspec/changes/archive/2026-10-05-fix-pending-list-journal-index/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-05-fix-pending-list-journal-index/STATISTICS.md) |
| BR03 | [reset-cab-state-before-new-session](openspec/changes/archive/2026-10-05-reset-cab-state-before-new-session/) | Réinitialiser l’état CAB avant une nouvelle session | Broker | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-05-reset-cab-state-before-new-session/proposal.md) ; [tâches](openspec/changes/archive/2026-10-05-reset-cab-state-before-new-session/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-05-reset-cab-state-before-new-session/STATISTICS.md) |
| CO01 | [add-concurrent-cismp-runs](openspec/changes/archive/2026-10-13-add-concurrent-cismp-runs/) | Prendre en charge les RUN CISMP concurrents | Coordination | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-13-add-concurrent-cismp-runs/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-add-concurrent-cismp-runs/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-add-concurrent-cismp-runs/STATISTICS.md) |
| CO02 | [minimize-integration-exclusion](openspec/changes/archive/2026-10-16-minimize-integration-exclusion/) | Réduire l'exclusion d'intégration — premier lot validé | Coordination | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-16-minimize-integration-exclusion/proposal.md) ; [tâches](openspec/changes/archive/2026-10-16-minimize-integration-exclusion/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-16-minimize-integration-exclusion/STATISTICS.md) |
| CO03 | [add-resource-scoped-coordination-1-3-0](openspec/changes/archive/2026-10-17-add-resource-scoped-coordination-1-3-0/) | CAB 1.3.0 — coordination atomique par ressource | Coordination | ARCHIVÉ | 39/39 | [proposition](openspec/changes/archive/2026-10-17-add-resource-scoped-coordination-1-3-0/proposal.md) ; [tâches](openspec/changes/archive/2026-10-17-add-resource-scoped-coordination-1-3-0/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-17-add-resource-scoped-coordination-1-3-0/STATISTICS.md) |
| CO04 | [fix-stopped-run-rereservation](openspec/changes/archive/2026-10-20-fix-stopped-run-rereservation/) | Reprise d'un RUN après arrêt et libération | Coordination | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-20-fix-stopped-run-rereservation/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-fix-stopped-run-rereservation/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-fix-stopped-run-rereservation/STATISTICS.md) |
| CO05 | [add-container-test-resource-locking](openspec/changes/archive/2026-10-25-add-container-test-resource-locking/) | CAB 1.10.0 — ressources de test et rafraîchissement du moniteur | Coordination | ARCHIVÉ | 15/15 | [proposition](openspec/changes/archive/2026-10-25-add-container-test-resource-locking/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-add-container-test-resource-locking/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-add-container-test-resource-locking/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-add-container-test-resource-locking/STATISTICS.md) |
| CT01 | [fix-decision-request-id-correlation](openspec/changes/archive/2026-09-11-fix-decision-request-id-correlation/) | Corriger la corrélation des décisions par requestId | Contrôle et supervision | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-09-11-fix-decision-request-id-correlation/proposal.md) ; [tâches](openspec/changes/archive/2026-09-11-fix-decision-request-id-correlation/tasks.md) |
| CT02 | [add-manual-cab-decision-mode](openspec/changes/archive/2026-09-15-add-manual-cab-decision-mode/) | Ajouter le mode de décision manuelle CAB | Contrôle et supervision | ARCHIVÉ | 4/4 | [proposition](openspec/changes/archive/2026-09-15-add-manual-cab-decision-mode/proposal.md) ; [tâches](openspec/changes/archive/2026-09-15-add-manual-cab-decision-mode/tasks.md) |
| CT03 | [allow-generic-controller-workspace](openspec/changes/archive/2026-09-15-allow-generic-controller-workspace/) | Accepter un workspace générique pour le contrôleur | Contrôle et supervision | ARCHIVÉ | 4/4 | [proposition](openspec/changes/archive/2026-09-15-allow-generic-controller-workspace/proposal.md) ; [tâches](openspec/changes/archive/2026-09-15-allow-generic-controller-workspace/tasks.md) |
| CT04 | [fix-native-command-correlation](openspec/changes/archive/2026-09-15-fix-native-command-correlation/) | Corriger la corrélation des commandes natives | Contrôle et supervision | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-09-15-fix-native-command-correlation/proposal.md) ; [tâches](openspec/changes/archive/2026-09-15-fix-native-command-correlation/tasks.md) |
| CT05 | [add-pending-approval-controller-reminders](openspec/changes/archive/2026-09-18-add-pending-approval-controller-reminders/) | Proposition | Contrôle et supervision | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-09-18-add-pending-approval-controller-reminders/proposal.md) ; [tâches](openspec/changes/archive/2026-09-18-add-pending-approval-controller-reminders/tasks.md) |
| CT06 | [validate-decision-request-id-e2e](openspec/changes/archive/2026-09-25-validate-decision-request-id-e2e/) | Valider de bout en bout la corrélation requestId | Contrôle et supervision | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-09-25-validate-decision-request-id-e2e/proposal.md) ; [tâches](openspec/changes/archive/2026-09-25-validate-decision-request-id-e2e/tasks.md) |
| CT07 | [fix-manual-controller-reminders](openspec/changes/archive/2026-10-06-fix-manual-controller-reminders/) | Préserver la décision manuelle pendant les rappels | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-06-fix-manual-controller-reminders/proposal.md) ; [tâches](openspec/changes/archive/2026-10-06-fix-manual-controller-reminders/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-06-fix-manual-controller-reminders/STATISTICS.md) |
| CT08 | [fix-controller-job-restoration-errors](openspec/changes/archive/2026-10-10-fix-controller-job-restoration-errors/) | Traiter explicitement les erreurs de restauration du job | Contrôle et supervision | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-10-fix-controller-job-restoration-errors/proposal.md) ; [tâches](openspec/changes/archive/2026-10-10-fix-controller-job-restoration-errors/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-10-fix-controller-job-restoration-errors/STATISTICS.md) |
| CT09 | [add-terminal-gate](openspec/changes/archive/2026-10-13-add-terminal-gate/) | Proposal | Contrôle et supervision | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-13-add-terminal-gate/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-add-terminal-gate/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-add-terminal-gate/STATISTICS.md) |
| CT10 | [reject-invalid-restored-job-contracts](openspec/changes/archive/2026-10-13-reject-invalid-restored-job-contracts/) | Refuser les contrats de job restaurés invalides | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-13-reject-invalid-restored-job-contracts/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-reject-invalid-restored-job-contracts/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-reject-invalid-restored-job-contracts/STATISTICS.md) |
| CT11 | [prevent-native-permission-bypass](openspec/changes/archive/2026-10-14-prevent-native-permission-bypass/) | Prévenir les exécutions natives sans permission CAB | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-14-prevent-native-permission-bypass/proposal.md) ; [tâches](openspec/changes/archive/2026-10-14-prevent-native-permission-bypass/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-14-prevent-native-permission-bypass/STATISTICS.md) |
| CT12 | [configure-controller-command-length-limit](openspec/changes/archive/2026-10-20-configure-controller-command-length-limit/) | Limite configurable des commandes du contrôleur CAB | Contrôle et supervision | ARCHIVÉ | 11/11 | [proposition](openspec/changes/archive/2026-10-20-configure-controller-command-length-limit/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-configure-controller-command-length-limit/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-configure-controller-command-length-limit/STATISTICS.md) |
| CT13 | [support-opencode-v2-only-transport](openspec/changes/archive/2026-10-28-support-opencode-v2-only-transport/) | Migration exclusive vers OpenCode V2 | Contrôle et supervision | ARCHIVÉ | 14/14 | [proposition](openspec/changes/archive/2026-10-28-support-opencode-v2-only-transport/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-support-opencode-v2-only-transport/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-support-opencode-v2-only-transport/STATISTICS.md) |
| CT14 | [fix-native-v2-pagination-and-preflight-2-1-5](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/) | Pagination et preuve native OpenCode — CAB 2.1.5 | Contrôle et supervision | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/tasks.md) ; [design](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/design.md) |
| DIS01 | [correct-plugin-layout-traceability](openspec/changes/archive/2026-09-11-correct-plugin-layout-traceability/) | Corriger la traçabilité de l’arborescence du plugin | Maintenance et distribution | ARCHIVÉ | 4/4 | [proposition](openspec/changes/archive/2026-09-11-correct-plugin-layout-traceability/proposal.md) ; [tâches](openspec/changes/archive/2026-09-11-correct-plugin-layout-traceability/tasks.md) |
| DIS02 | [add-cab-plugin-update-command](openspec/changes/archive/2026-09-19-add-cab-plugin-update-command/) | Ajouter la commande de mise à jour du plugin CAB | Maintenance et distribution | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-09-19-add-cab-plugin-update-command/proposal.md) ; [tâches](openspec/changes/archive/2026-09-19-add-cab-plugin-update-command/tasks.md) |
| DIS03 | [add-cab-command-profile-update](openspec/changes/archive/2026-09-21-add-cab-command-profile-update/) | Actualiser la commande CAB du profil Codex | Maintenance et distribution | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-09-21-add-cab-command-profile-update/proposal.md) ; [tâches](openspec/changes/archive/2026-09-21-add-cab-command-profile-update/tasks.md) |
| DIS04 | [add-cab-update-version-summary](openspec/changes/archive/2026-09-21-add-cab-update-version-summary/) | Résumer les versions après mise à jour CAB | Maintenance et distribution | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-09-21-add-cab-update-version-summary/proposal.md) ; [tâches](openspec/changes/archive/2026-09-21-add-cab-update-version-summary/tasks.md) |
| DIS05 | [align-cab-components-1-1-0](openspec/changes/archive/2026-10-15-align-cab-components-1-1-0/) | Alignement des briques CAB sur 1.1.0 | Maintenance et distribution | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-15-align-cab-components-1-1-0/proposal.md) ; [tâches](openspec/changes/archive/2026-10-15-align-cab-components-1-1-0/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-15-align-cab-components-1-1-0/STATISTICS.md) |
| DIS06 | [align-cab-components-1-2-0](openspec/changes/archive/2026-10-16-align-cab-components-1-2-0/) | Aligner les briques CAB sur 1.2.0 | Maintenance et distribution | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-16-align-cab-components-1-2-0/proposal.md) ; [tâches](openspec/changes/archive/2026-10-16-align-cab-components-1-2-0/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-16-align-cab-components-1-2-0/STATISTICS.md) |
| DIS07 | [add-cab-uppercase-update-alias](openspec/changes/archive/2026-10-27-add-cab-uppercase-update-alias/) | Ajouter les commandes canoniques CAB et CABU | Maintenance et distribution | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-27-add-cab-uppercase-update-alias/proposal.md) ; [tâches](openspec/changes/archive/2026-10-27-add-cab-uppercase-update-alias/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-27-add-cab-uppercase-update-alias/STATISTICS.md) |
| DIS08 | [add-cabu-skill-plugin-command](openspec/changes/archive/2026-10-27-add-cabu-skill-plugin-command/) | Proposal | Maintenance et distribution | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-27-add-cabu-skill-plugin-command/proposal.md) ; [tâches](openspec/changes/archive/2026-10-27-add-cabu-skill-plugin-command/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-27-add-cabu-skill-plugin-command/STATISTICS.md) |
| DIS09 | [align-uppercase-cab-identities-2-1-1](openspec/changes/archive/2026-10-28-align-uppercase-cab-identities-2-1-1/) | Aligner les identités publiques CAB sur 2.1.1 | Maintenance et distribution | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-28-align-uppercase-cab-identities-2-1-1/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-align-uppercase-cab-identities-2-1-1/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-align-uppercase-cab-identities-2-1-1/STATISTICS.md) |
| L1 | [fix-orphaned-validation-admission](openspec/changes/archive/2026-10-25-fix-orphaned-validation-admission/) | Corriger l’admission des validations orphelines | Contrôle et supervision | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-25-fix-orphaned-validation-admission/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-fix-orphaned-validation-admission/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-fix-orphaned-validation-admission/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-fix-orphaned-validation-admission/STATISTICS.md) |
| L2 | [support-frozen-recovery-controller-maintenance](openspec/changes/archive/2026-10-25-support-frozen-recovery-controller-maintenance/) | Maintenir le contrôleur pendant une récupération gelée | Maintenance et distribution | ARCHIVÉ | 14/14 | [proposition](openspec/changes/archive/2026-10-25-support-frozen-recovery-controller-maintenance/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-support-frozen-recovery-controller-maintenance/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-support-frozen-recovery-controller-maintenance/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-support-frozen-recovery-controller-maintenance/STATISTICS.md) |
| MAI01 | [update-active-cab-components](openspec/changes/archive/2026-10-20-update-active-cab-components/) | Mise à jour contrôlée des briques CAB actives | Maintenance et distribution | ARCHIVÉ | 11/11 | [proposition](openspec/changes/archive/2026-10-20-update-active-cab-components/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-update-active-cab-components/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-update-active-cab-components/STATISTICS.md) |
| MAI02 | [fix-broker-worker-child-proof](openspec/changes/archive/2026-10-25-fix-broker-worker-child-proof/) | Reconnaissance du broker créé depuis un thread OpenCode | Maintenance et distribution | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-10-25-fix-broker-worker-child-proof/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-fix-broker-worker-child-proof/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-fix-broker-worker-child-proof/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-fix-broker-worker-child-proof/STATISTICS.md) |
| MAI03 | [fix-historical-test-resource-recovery](openspec/changes/archive/2026-10-25-fix-historical-test-resource-recovery/) | Compatibilité historique et récupération en avant 1.10.1 | Maintenance et distribution | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-25-fix-historical-test-resource-recovery/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-fix-historical-test-resource-recovery/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-fix-historical-test-resource-recovery/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-fix-historical-test-resource-recovery/STATISTICS.md) |
| MAI04 | [fix-large-maintenance-registry-1-10-1](openspec/changes/archive/2026-10-25-fix-large-maintenance-registry-1-10-1/) | CAB 1.10.1 — lectures bornées du registre de maintenance | Maintenance et distribution | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-25-fix-large-maintenance-registry-1-10-1/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-fix-large-maintenance-registry-1-10-1/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-fix-large-maintenance-registry-1-10-1/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-fix-large-maintenance-registry-1-10-1/STATISTICS.md) |
| MAI05 | [fix-readonly-broker-1-9-upgrade-1-10](openspec/changes/archive/2026-10-25-fix-readonly-broker-1-9-upgrade-1-10/) | Maintenance reuse-readonly 1.9.0 vers 1.10.0 | Maintenance et distribution | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-10-25-fix-readonly-broker-1-9-upgrade-1-10/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-fix-readonly-broker-1-9-upgrade-1-10/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-fix-readonly-broker-1-9-upgrade-1-10/STATISTICS.md) |
| MAI06 | [support-readonly-broker-reuse](openspec/changes/archive/2026-10-25-support-readonly-broker-reuse/) | Réutiliser le broker externe en lecture seule | Maintenance et distribution | ARCHIVÉ | 11/11 | [proposition](openspec/changes/archive/2026-10-25-support-readonly-broker-reuse/proposal.md) ; [tâches](openspec/changes/archive/2026-10-25-support-readonly-broker-reuse/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-25-support-readonly-broker-reuse/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-25-support-readonly-broker-reuse/STATISTICS.md) |
| MAI07 | [automate-cab-update-lifecycle-1-10-8](openspec/changes/archive/2026-10-27-automate-cab-update-lifecycle-1-10-8/) | Forcer la mise à jour CABU et aligner les briques en 1.10.9 | Maintenance et distribution | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-27-automate-cab-update-lifecycle-1-10-8/proposal.md) ; [tâches](openspec/changes/archive/2026-10-27-automate-cab-update-lifecycle-1-10-8/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-27-automate-cab-update-lifecycle-1-10-8/STATISTICS.md) |
| MAI08 | [fix-maintenance-ownership-and-paused-orphan-rejection](openspec/changes/archive/2026-10-27-fix-maintenance-ownership-and-paused-orphan-rejection/) | CAB 1.10.7 — propriétaires et demande orpheline en pause | Maintenance et distribution | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-27-fix-maintenance-ownership-and-paused-orphan-rejection/proposal.md) ; [tâches](openspec/changes/archive/2026-10-27-fix-maintenance-ownership-and-paused-orphan-rejection/tasks.md) ; [VALIDATION.md](openspec/changes/archive/2026-10-27-fix-maintenance-ownership-and-paused-orphan-rejection/VALIDATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-27-fix-maintenance-ownership-and-paused-orphan-rejection/STATISTICS.md) |
| MAI09 | [fix-runtime-recovery-and-fast-cabu-update](openspec/changes/archive/2026-10-28-fix-runtime-recovery-and-fast-cabu-update/) | Fiabiliser la récupération runtime et accélérer CABU | Maintenance et distribution | ARCHIVÉ | 9/9 | [proposition](openspec/changes/archive/2026-10-28-fix-runtime-recovery-and-fast-cabu-update/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-fix-runtime-recovery-and-fast-cabu-update/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-fix-runtime-recovery-and-fast-cabu-update/STATISTICS.md) |
| MAI10 | [fix-update-credentials-and-mixed-layout-2-1-3](openspec/changes/archive/2026-10-28-fix-update-credentials-and-mixed-layout-2-1-3/) | Fiabiliser la mise à jour CAB 2.1.3 | Maintenance et distribution | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-28-fix-update-credentials-and-mixed-layout-2-1-3/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-fix-update-credentials-and-mixed-layout-2-1-3/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-fix-update-credentials-and-mixed-layout-2-1-3/STATISTICS.md) |
| MAI11 | [qualify-historical-bootstrap-2-1-5](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/) | Qualifier le banc historique CAB 1.7.1 vers 2.1.5 | Maintenance et distribution | ARCHIVÉ | 4/4 | [proposition](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/STATISTICS.md) |
| MOD01 | [add-opencode-model-preflight](openspec/changes/archive/2026-10-13-add-opencode-model-preflight/) | Ajouter le prévol du modèle OpenCode | Modèles | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-10-13-add-opencode-model-preflight/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-add-opencode-model-preflight/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-add-opencode-model-preflight/STATISTICS.md) |
| MOD02 | [add-session-provider-read-limit](openspec/changes/archive/2026-10-26-add-session-provider-read-limit/) | Budget de lecture fournisseur défini par la session | Modèles | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-10-26-add-session-provider-read-limit/proposal.md) ; [tâches](openspec/changes/archive/2026-10-26-add-session-provider-read-limit/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-26-add-session-provider-read-limit/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-26-add-session-provider-read-limit/STATISTICS.md) |
| MOD03 | [fix-pllm-controller-binding-and-native-preflight](openspec/changes/archive/2026-10-26-fix-pllm-controller-binding-and-native-preflight/) | Raccord PLLM, fournisseur natif et variante OpenCode | Modèles | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-26-fix-pllm-controller-binding-and-native-preflight/proposal.md) ; [tâches](openspec/changes/archive/2026-10-26-fix-pllm-controller-binding-and-native-preflight/tasks.md) ; [QUALIFICATION.md](openspec/changes/archive/2026-10-26-fix-pllm-controller-binding-and-native-preflight/QUALIFICATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-26-fix-pllm-controller-binding-and-native-preflight/STATISTICS.md) |
| MOD04 | [use-medium-coding-reasoning-1-10-6](openspec/changes/archive/2026-10-27-use-medium-coding-reasoning-1-10-6/) | Utiliser medium comme raisonnement automatique par défaut | Modèles | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-27-use-medium-coding-reasoning-1-10-6/proposal.md) ; [tâches](openspec/changes/archive/2026-10-27-use-medium-coding-reasoning-1-10-6/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-27-use-medium-coding-reasoning-1-10-6/STATISTICS.md) |
| MOD05 | [support-pllm-catalog-3-7-2-1-4](openspec/changes/archive/2026-10-28-support-pllm-catalog-3-7-2-1-4/) | Compatibilité PLLM 2/6 et 3/7 — CAB 2.1.4 | Modèles | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-10-28-support-pllm-catalog-3-7-2-1-4/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-support-pllm-catalog-3-7-2-1-4/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-support-pllm-catalog-3-7-2-1-4/STATISTICS.md) |
| OBS01 | [add-cab-status-run-summary](openspec/changes/archive/2026-10-16-add-cab-status-run-summary/) | Ajouter le résumé des RUN à cab status | Observation et statistiques | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-16-add-cab-status-run-summary/proposal.md) ; [tâches](openspec/changes/archive/2026-10-16-add-cab-status-run-summary/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-16-add-cab-status-run-summary/STATISTICS.md) |
| OBS02 | [add-local-web-monitor](openspec/changes/archive/2026-10-20-add-local-web-monitor/) | Supervision web locale CAB | Observation et statistiques | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-20-add-local-web-monitor/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-add-local-web-monitor/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-add-local-web-monitor/STATISTICS.md) |
| OBS03 | [add-monitor-management-1-7-0](openspec/changes/archive/2026-10-20-add-monitor-management-1-7-0/) | Gestion locale du moniteur CAB 1.7.0 | Observation et statistiques | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-20-add-monitor-management-1-7-0/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-add-monitor-management-1-7-0/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-add-monitor-management-1-7-0/STATISTICS.md) |
| OBS04 | [add-run-lifecycle-steps](openspec/changes/archive/2026-10-20-add-run-lifecycle-steps/) | Étapes du RUN et versions observées | Observation et statistiques | ARCHIVÉ | 9/9 | [proposition](openspec/changes/archive/2026-10-20-add-run-lifecycle-steps/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-add-run-lifecycle-steps/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-add-run-lifecycle-steps/STATISTICS.md) |
| OBS05 | [bootstrap-monitor-before-preflight](openspec/changes/archive/2026-10-20-bootstrap-monitor-before-preflight/) | Préparer le moniteur avant les prévols | Observation et statistiques | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-20-bootstrap-monitor-before-preflight/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-bootstrap-monitor-before-preflight/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-bootstrap-monitor-before-preflight/STATISTICS.md) |
| OBS06 | [start-monitor-with-cab](openspec/changes/archive/2026-10-20-start-monitor-with-cab/) | Démarrage du monitoring par /cab start | Observation et statistiques | ARCHIVÉ | 9/9 | [proposition](openspec/changes/archive/2026-10-20-start-monitor-with-cab/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-start-monitor-with-cab/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-start-monitor-with-cab/STATISTICS.md) |
| OBS07 | [fix-monitor-manual-view-and-task-order](openspec/changes/archive/2026-10-26-fix-monitor-manual-view-and-task-order/) | CAB Monitor : vue manuelle persistante, en-tête et classement | Observation et statistiques | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-26-fix-monitor-manual-view-and-task-order/proposal.md) ; [tâches](openspec/changes/archive/2026-10-26-fix-monitor-manual-view-and-task-order/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-26-fix-monitor-manual-view-and-task-order/STATISTICS.md) |
| OBS08 | [add-monitor-lot-code-column](openspec/changes/archive/2026-10-28-add-monitor-lot-code-column/) | Colonne codes de lot du moniteur — CAB 2.1.2 | Observation et statistiques | ARCHIVÉ | 5/5 | [proposition](openspec/changes/archive/2026-10-28-add-monitor-lot-code-column/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-add-monitor-lot-code-column/tasks.md) ; [VALIDATION.md](openspec/changes/archive/2026-10-28-add-monitor-lot-code-column/VALIDATION.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-add-monitor-lot-code-column/STATISTICS.md) |
| OBS09 | [fix-monitor-historical-lot-codes](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/) | Reconnaître les codes historiques L1 et L2 dans le moniteur | Observation et statistiques | ARCHIVÉ | 4/4 | [proposition](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/STATISTICS.md) |
| SPE01 | [establish-project-consistency](openspec/changes/archive/2026-09-11-establish-project-consistency/) | Établir la cohérence du projet CAB | Cohérence documentaire | ARCHIVÉ | 9/9 | [proposition](openspec/changes/archive/2026-09-11-establish-project-consistency/proposal.md) ; [tâches](openspec/changes/archive/2026-09-11-establish-project-consistency/tasks.md) |
| SPE02 | [clarify-cab-specification-consistency](openspec/changes/archive/2026-10-13-clarify-cab-specification-consistency/) | Clarifier la cohérence des spécifications CAB | Cohérence documentaire | ARCHIVÉ | 10/10 | [proposition](openspec/changes/archive/2026-10-13-clarify-cab-specification-consistency/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-clarify-cab-specification-consistency/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-clarify-cab-specification-consistency/STATISTICS.md) |
| SPE03 | [reconcile-active-cab-spec-deltas](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/) | Réconcilier les deltas OpenSpec CAB actifs | Cohérence documentaire | ARCHIVÉ | 9/9 | [proposition](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/STATISTICS.md) |
| SPE04 | [reconcile-pllm-waiting-policy](openspec/changes/archive/2026-10-27-reconcile-pllm-waiting-policy/) | Réconcilier la politique d’attente PLLM | Cohérence documentaire | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-27-reconcile-pllm-waiting-policy/proposal.md) ; [tâches](openspec/changes/archive/2026-10-27-reconcile-pllm-waiting-policy/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-27-reconcile-pllm-waiting-policy/STATISTICS.md) |
| STA01 | [add-cab-archive-statistics](openspec/changes/archive/2026-10-13-add-cab-archive-statistics/) | Ajouter les statistiques d’archivage CAB | Observation et statistiques | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-13-add-cab-archive-statistics/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-add-cab-archive-statistics/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-add-cab-archive-statistics/STATISTICS.md) |
| STA02 | [optimize-cab-statistics-and-integration](openspec/changes/archive/2026-10-15-optimize-cab-statistics-and-integration/) | Statistiques natives et réduction des attentes CAB | Observation et statistiques | ARCHIVÉ | 13/13 | [proposition](openspec/changes/archive/2026-10-15-optimize-cab-statistics-and-integration/proposal.md) ; [tâches](openspec/changes/archive/2026-10-15-optimize-cab-statistics-and-integration/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-15-optimize-cab-statistics-and-integration/STATISTICS.md) |
| STA03 | [integrate-observation-statistics](openspec/changes/archive/2026-10-17-integrate-observation-statistics/) | Intégrer les statistiques d’observation | Observation et statistiques | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-17-integrate-observation-statistics/proposal.md) ; [tâches](openspec/changes/archive/2026-10-17-integrate-observation-statistics/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-17-integrate-observation-statistics/STATISTICS.md) |
| STA04 | [add-web-statistics-and-retention-1-6-0](openspec/changes/archive/2026-10-20-add-web-statistics-and-retention-1-6-0/) | Statistiques web et purge des historiques CAB 1.6.0 | Observation et statistiques | ARCHIVÉ | 12/12 | [proposition](openspec/changes/archive/2026-10-20-add-web-statistics-and-retention-1-6-0/proposal.md) ; [tâches](openspec/changes/archive/2026-10-20-add-web-statistics-and-retention-1-6-0/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-20-add-web-statistics-and-retention-1-6-0/STATISTICS.md) |
| SUP01 | [add-persistent-job-supervisor](openspec/changes/archive/2026-09-25-add-persistent-job-supervisor/) | Proposal | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-09-25-add-persistent-job-supervisor/proposal.md) ; [tâches](openspec/changes/archive/2026-09-25-add-persistent-job-supervisor/tasks.md) |
| SUP02 | [fix-cab-session-recovery](openspec/changes/archive/2026-10-08-fix-cab-session-recovery/) | Proposal | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-08-fix-cab-session-recovery/proposal.md) ; [tâches](openspec/changes/archive/2026-10-08-fix-cab-session-recovery/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-08-fix-cab-session-recovery/STATISTICS.md) |
| SUP03 | [allow-cab-reset-after-failed-recovery](openspec/changes/archive/2026-10-10-allow-cab-reset-after-failed-recovery/) | Autoriser la réinitialisation après récupération échouée | Contrôle et supervision | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-10-allow-cab-reset-after-failed-recovery/proposal.md) ; [tâches](openspec/changes/archive/2026-10-10-allow-cab-reset-after-failed-recovery/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-10-allow-cab-reset-after-failed-recovery/STATISTICS.md) |
| SUP04 | [fix-automatic-preflight-recovery](openspec/changes/archive/2026-10-10-fix-automatic-preflight-recovery/) | Corriger la récupération des prévols automatiques | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-10-fix-automatic-preflight-recovery/proposal.md) ; [tâches](openspec/changes/archive/2026-10-10-fix-automatic-preflight-recovery/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-10-fix-automatic-preflight-recovery/STATISTICS.md) |
| SUP05 | [fix-cab-terminal-gate-and-supervision-scope](openspec/changes/archive/2026-10-10-fix-cab-terminal-gate-and-supervision-scope/) | Corriger le gate terminal et le périmètre de supervision | Contrôle et supervision | ARCHIVÉ | 6/6 | [proposition](openspec/changes/archive/2026-10-10-fix-cab-terminal-gate-and-supervision-scope/proposal.md) ; [tâches](openspec/changes/archive/2026-10-10-fix-cab-terminal-gate-and-supervision-scope/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-10-fix-cab-terminal-gate-and-supervision-scope/STATISTICS.md) |
| SUP06 | [retain-session-after-divergent-recovery-preflight](openspec/changes/archive/2026-10-10-retain-session-after-divergent-recovery-preflight/) | Conserver la session après un prévol de récupération divergent | Contrôle et supervision | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-10-retain-session-after-divergent-recovery-preflight/proposal.md) ; [tâches](openspec/changes/archive/2026-10-10-retain-session-after-divergent-recovery-preflight/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-10-retain-session-after-divergent-recovery-preflight/STATISTICS.md) |
| SUP07 | [update-cab-orchestration-cadences](openspec/changes/archive/2026-10-10-update-cab-orchestration-cadences/) | Définir les cadences de l’orchestration CAB | Contrôle et supervision | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-10-update-cab-orchestration-cadences/proposal.md) ; [tâches](openspec/changes/archive/2026-10-10-update-cab-orchestration-cadences/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-10-update-cab-orchestration-cadences/STATISTICS.md) |
| SUP08 | [complete-supervisor-public-status](openspec/changes/archive/2026-10-13-complete-supervisor-public-status/) | Compléter le statut public du superviseur | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-13-complete-supervisor-public-status/proposal.md) ; [tâches](openspec/changes/archive/2026-10-13-complete-supervisor-public-status/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-13-complete-supervisor-public-status/STATISTICS.md) |
| SUP09 | [fix-recovery-retry-after-mcp-timeout](openspec/changes/archive/2026-10-14-fix-recovery-retry-after-mcp-timeout/) | Autoriser le retry réconcilié après timeout MCP | Contrôle et supervision | ARCHIVÉ | 8/8 | [proposition](openspec/changes/archive/2026-10-14-fix-recovery-retry-after-mcp-timeout/proposal.md) ; [tâches](openspec/changes/archive/2026-10-14-fix-recovery-retry-after-mcp-timeout/tasks.md) ; [STATISTICS.md](openspec/changes/archive/2026-10-14-fix-recovery-retry-after-mcp-timeout/STATISTICS.md) |
| SUP10 | [fix-cab-shutdown-on-opencode-exit](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/) | Fermeture propre de CAB avec OpenCode — 2.1.6 | Contrôle et supervision | ARCHIVÉ | 7/7 | [proposition](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/proposal.md) ; [tâches](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/tasks.md) ; [design](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/design.md) |

**État vérifié : 105 dossiers d’archive OpenSpec ; 76 codes attestés et 78 entrées documentées ici**, dont les deux archives sans code. Les 27 autres dossiers restent hors cartographie détaillée jusqu’à ACL ; le total de leurs tâches et codes n’est pas inféré. Les attributions CAB-ACL-R4 et CAB-ACL-R5 et les 76 codes connus sont conservés. Le relevé ACL initial portait sur 72 archives et 597 tâches ; il reste historique. Les suivis distincts de CT14 et SUP10 restent consignés. Aucune attribution n’est déduite de cette cartographie. Le [registre](openspec/BATCH_CODES.md) conserve les preuves d’attribution, y compris les annotations rétrospectives.

Archive sans code attribué : [restore-approved-native-operations](openspec/changes/archive/2026-11-02-restore-approved-native-operations/), « Restaurer sûrement les opérations natives approuvées », contrôle et supervision, source 2.1.63 qualifiée et archivée ; publication et activation CABU sont suivies séparément. Aucune attribution ou réservation ACL n’est faite.

Archive sans code attribué : [reconcile-terminal-native-operations](openspec/changes/archive/2026-11-02-reconcile-terminal-native-operations/), contrôle et supervision, source 2.1.64 qualifiée et archivée ; publication et activation CABU sont suivies séparément. Aucune attribution ou réservation ACL n’est faite.

Archive sans code attribué : [correlate-running-codemode-validation](openspec/changes/archive/2026-11-02-correlate-running-codemode-validation/), contrôle et supervision, source 2.1.65 publiée et activée via CABU ; les quatre composants ont été vérifiés. Aucune attribution ou réservation ACL n’est faite.

Archive sans code attribué : [reconcile-running-codemode-validation](openspec/changes/archive/2026-11-02-reconcile-running-codemode-validation/), contrôle et supervision, source 2.1.65 qualifiée et archivée ; publication et activation CABU sont suivies séparément. Aucune attribution ou réservation ACL n’est faite.

## 5. Registre des dépendances

Les cinq relations suivantes sont **directes et documentées**. Leur satisfaction est limitée à la phase historique indiquée ; elle ne vaut pas disponibilité actuelle des composants. Vérification documentaire des sources et tâches : 28 octobre 2026. Les sources conservent les dates et résultats de leurs propres qualifications. Une dépendance de phase ne bloque pas par elle-même tout le change.

```mermaid
flowchart LR
    CT06["CT06 — validate decision request id e2e"]
    CT01["CT01 — fix decision request id correlation"]
    SPE02["SPE02 — clarify cab specification consistency"]
    SPE03["SPE03 — reconcile active cab spec deltas"]
    CT09["CT09 — add terminal gate"]
    STA01["STA01 — add cab archive statistics"]
    L2["L2 — support frozen recovery controller maintenance"]
    L1["L1 — fix orphaned validation admission"]
    CT06 -->|"Qualification E2E du correctif de corrélation"| CT01
    SPE02 -->|"Clarification après rapprochement des deltas"| SPE03
    SPE03 -->|"Rapprochement du delta du gate"| CT09
    SPE03 -->|"Rapprochement du delta statistique"| STA01
    L2 -->|"Chaîne de qualification REJECTION_ONLY"| L1
```

| Dépendant et change | Prérequis et change | Nature / phase affectée | Condition de satisfaction | État et portée | Sources / preuves |
|---|---|---|---|---|---|
| CT06 — validate-decision-request-id-e2e | CT01 — fix-decision-request-id-correlation | Qualification E2E du correctif de corrélation | Disposer du correctif de corrélation et de son parcours contrôleur pour exécuter la qualification E2E | SATISFAITE au niveau documentaire historique ; disponibilité actuelle NON VÉRIFIÉE | [CT06 — proposal.md](openspec/changes/archive/2026-09-25-validate-decision-request-id-e2e/proposal.md) ; [CT01 — tasks.md](openspec/changes/archive/2026-09-11-fix-decision-request-id-correlation/tasks.md) ; [CT06 — tasks.md](openspec/changes/archive/2026-09-25-validate-decision-request-id-e2e/tasks.md) |
| SPE02 — clarify-cab-specification-consistency | SPE03 — reconcile-active-cab-spec-deltas | Clarification après rapprochement des deltas | Rapprochement préalable décrit dans la proposition SPE02, sans restauration d’exigences anciennes | SATISFAITE au niveau documentaire historique | [SPE02 — proposal.md](openspec/changes/archive/2026-10-13-clarify-cab-specification-consistency/proposal.md) ; [SPE03 — tasks.md](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/tasks.md) |
| SPE03 — reconcile-active-cab-spec-deltas | CT09 — add-terminal-gate | Rapprochement du delta du gate | Présence du delta du gate et comparaison aux références pour la phase documentaire du rapprochement | SATISFAITE pour l’artefact archivé | [SPE03 — proposal.md](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/proposal.md) ; [SPE03 — design.md](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/design.md) ; [CT09 — proposal.md](openspec/changes/archive/2026-10-13-add-terminal-gate/proposal.md) |
| SPE03 — reconcile-active-cab-spec-deltas | STA01 — add-cab-archive-statistics | Rapprochement du delta statistique | Présence du delta statistique et comparaison aux références pour la phase documentaire du rapprochement | SATISFAITE pour l’artefact archivé | [SPE03 — proposal.md](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/proposal.md) ; [SPE03 — design.md](openspec/changes/archive/2026-10-13-reconcile-active-cab-spec-deltas/design.md) ; [STA01 — proposal.md](openspec/changes/archive/2026-10-13-add-cab-archive-statistics/proposal.md) |
| L2 — support-frozen-recovery-controller-maintenance | L1 — fix-orphaned-validation-admission | Chaîne de qualification REJECTION_ONLY | Qualification de la réconciliation, rejet explicite, polling MCP et retry conservés par la maintenance gelée | SATISFAITE selon la qualification source historique ; activation actuelle NON VÉRIFIÉE | [L2 — QUALIFICATION.md](openspec/changes/archive/2026-10-25-support-frozen-recovery-controller-maintenance/QUALIFICATION.md) ; [L1 — STATISTICS.md](openspec/changes/archive/2026-10-25-fix-orphaned-validation-admission/STATISTICS.md) |

La relation SPE02 → SPE03 entraîne les prérequis documentaires transitifs CT09 et STA01 ; ils ne sont pas redessinés comme de nouvelles dépendances directes. Aucun cycle dans ces cinq relations. Ce constat est limité au graphe documenté ; l’absence de relation recensée ne démontre pas l’absence de toute autre dépendance.

### Relations documentaires et coordination sans flèche de dépendance

| Lots | Relation constatée | Source |
|---|---|---|
| DIS01 / SPE01 | Correction documentaire de l’arborescence annoncée dans le change initial ; aucune réouverture | [DIS01 — proposal.md](openspec/changes/archive/2026-09-11-correct-plugin-layout-traceability/proposal.md) |
| CO03 / STA03 | Fonctions qualifiées et archivées dans un même cycle source 1.3.0 ; aucune dépendance réciproque inventée | [CO03 — proposal.md](openspec/changes/archive/2026-10-17-add-resource-scoped-coordination-1-3-0/proposal.md) ; [STA03 — proposal.md](openspec/changes/archive/2026-10-17-integrate-observation-statistics/proposal.md) |
| CT10 / SUP01 | Référence historique au contrat de supervision ; aucun blocage actuel démontré | [CT10 — design.md](openspec/changes/archive/2026-10-13-reject-invalid-restored-job-contracts/design.md) |
| DIS07 / SPE04 | Préservation d’un change alors actif pendant la préparation des commandes ; état actuel archivé | [DIS07 — proposal.md](openspec/changes/archive/2026-10-27-add-cab-uppercase-update-alias/proposal.md) ; [SPE04 — proposal.md](openspec/changes/archive/2026-10-27-reconcile-pllm-waiting-policy/proposal.md) |

### Prérequis externes et disponibilité actuelle

Les propositions CT13 et MOD05 documentent respectivement le contrat OpenCode V2 authentifié et les couples admissibles de catalogue PLLM. Les accès aux services et catalogues réels ne sont pas vérifiés par ACL : **NON VÉRIFIÉE** pour leur disponibilité actuelle. Les anciens profils et versions cités dans les changes de maintenance sont des conditions de transition à revérifier avant utilisation ; ils ne créent pas une chaîne de dépendances déduite des numéros de version.

Sources : [CT13 — proposal.md](openspec/changes/archive/2026-10-28-support-opencode-v2-only-transport/proposal.md) ; [MOD05 — proposal.md](openspec/changes/archive/2026-10-28-support-pllm-catalog-3-7-2-1-4/proposal.md) ; [cadrage technique](TECHNICAL.md) ; [cadrage de construction](BUILD.md).

## 6. Orientation de la progression

### Complément SCM découverte — 29 octobre 2026

`fix-codemode-discovery-literal-ack` : ARCHIVÉ, **code non attribué**, cible 2.1.9 ; 4/4 lots source validés, Node 487 réussis/26 ignorés/0 échec, Python 74/74. Aucun droit nouveau du diagnostic. [Qualification](openspec/changes/archive/2026-10-29-fix-codemode-discovery-literal-ack/QUALIFICATION.md). Activation 2.1.9 non effectuée ; attribution ultérieure par ACL.

```mermaid
flowchart TB
 discoveryAck["fix-codemode-discovery-literal-ack<br/>code non attribué — ARCHIVÉ"]
 classDef provisional fill:#fff4cc,stroke:#866400,stroke-dasharray:5 5
 class discoveryAck provisional
```

### Actualisation SCM Code Mode — 29 octobre 2026

`fix-opencode-codemode-native-proof-correlation` : ARCHIVÉ, **code non attribué**, cible source commune 2.1.8. Les cinq lots source sont validés : projection stricte, refus, chaîne native MCP/shell/écriture sous once, recovery complete et cohérence documentaire. Global final : Node 487 réussis, 26 ignorés, 0 échec ; Python 74/74. Archivage natif réussi. [Proposition](openspec/changes/archive/2026-10-29-fix-opencode-codemode-native-proof-correlation/proposal.md), [conception](openspec/changes/archive/2026-10-29-fix-opencode-codemode-native-proof-correlation/design.md), [tâches](openspec/changes/archive/2026-10-29-fix-opencode-codemode-native-proof-correlation/tasks.md). CABU 2.1.8 vérifié le 29 octobre ; reprise en cours, complément diagnostique ci-dessus requis. Attribution ultérieure par ACL.

```mermaid
flowchart TB
    codemodeProof["fix-opencode-codemode-native-proof-correlation<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff4cc,stroke:#866400,stroke-dasharray:5 5
    class codemodeProof provisional
```

### Actualisation SCM — 29 octobre 2026

Le change `fix-rejected-preflight-recovery-after-restart` est ARCHIVÉ, **code non attribué** : 5/5 tâches source validées, distribution 2.1.7, Node 481 réussis/27 ignorés/0 échec et Python 74/74. Archivage natif réussi ; CABU 2.1.7 vérifié le 29 octobre et transaction globale libérée. La reprise PA01 reste suspendue au raccord Code Mode, traité par le correctif ci-dessus. Sources : [proposition](openspec/changes/archive/2026-10-29-fix-rejected-preflight-recovery-after-restart/proposal.md), [tâches](openspec/changes/archive/2026-10-29-fix-rejected-preflight-recovery-after-restart/tasks.md), [qualification](openspec/changes/archive/2026-10-29-fix-rejected-preflight-recovery-after-restart/QUALIFICATION.md). Aucune dépendance nouvelle entre codes n'est déduite. L'attribution d'un code relève ultérieurement d'ACL.

```mermaid
flowchart TB
    rejectedRecovery["fix-rejected-preflight-recovery-after-restart<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff4cc,stroke:#866400,stroke-dasharray:5 5
    class rejectedRecovery provisional
```

Le change [fix-monitor-historical-lot-codes](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/proposal.md) est **ARCHIVÉ**, avec le code **OBS09**, attribué rétrospectivement par CAB-ACL-R2. Il appartient à l’observation du moniteur, d’après sa proposition et la capacité local-web-monitor. Cette attribution ne crée aucune dépendance nouvelle. Les 72 archives antérieures conservent leurs codes et leur état.

Le nœud OBS09 figure dans la vue « Observation et statistiques » ; il remplace le repère provisoire, sans doublonner le change.

| Archive complémentaire OBS09 | Réalisabilité et unités | Avancement | Sources et condition de réexamen |
|---|---|---|---|
| OBS09 — fix-monitor-historical-lot-codes | Sans objet après archivage ; correctif source réalisé et validé, sans prérequis externe pour les fixtures locales | Réalisation et validation source achevées : 4/4 tâches, 14/14 tests ciblés, OpenSpec cible valide et global standard/strict 16/16 ; archivage vérifié, déploiement et activation NON EFFECTUÉS | [proposition](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/proposal.md), [tâches](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/tasks.md), [tests](tests/web-monitor.test.mjs) ; tout engagement runtime exige un périmètre et des preuves distincts |

Au constat historique de clôture CT14, aucun change actif ne restait à sélectionner ; la clôture de CT14 est consignée ci-dessous. Le correctif source est réalisé, validé et archivé sur demande explicite du développeur. Aucun déploiement ni activation effectué. [STATISTICS.md](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/STATISTICS.md) conserve le bilan du change. Contrôles après archivage : OpenSpec global standard et strict **15/15** chacun ; tâches des archives **73/73**.

Pour une prochaine demande explicitement autorisée : revérifier l’inventaire, le mandat, les sources de vérité, les BLOCKERS.md éventuels et les preuves des prérequis. Examiner d’abord la réalisabilité immédiate des unités visées, puis le nombre et la difficulté des dépendances manquantes, l’effet de déblocage direct et transitif, la progression vérifiable et enfin l’effort et l’incertitude documentés. Aucun score numérique ou ordre de release n’est utilisé comme priorité.

Les prérequis externes non vérifiés interdisent de déduire une disponibilité. Les conditions de réexamen sont une nouvelle demande de travail, l’apparition d’un change actif ou d’une preuve nouvelle affectant un prérequis. Les données du relevé ACL (72 archives, 597 tâches et 60 rapports) restent historiques : après la clôture CT14, le périmètre courant contient 74 archives, 607 tâches et 62 rapports STATISTICS.md ; les douze absences historiques demeurent. Les estimations d’effort et la disponibilité opérationnelle nécessaires à une sélection future restent à établir pour son périmètre.

### Qualification historique archivée — MAI11

Le change [qualify-historical-bootstrap-2-1-5](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/proposal.md) est ARCHIVÉ sous le code MAI11, attribué rétrospectivement par CAB-ACL-R4. Il qualifie le paquet 1.7.1 authentifié et la transition 2.1.5 dans une copie complète isolée ; aucun déploiement ni activation réelle effectué.

Le nœud MAI11 figure dans la vue « Maintenance et distribution » et remplace le repère provisoire sans doublonner le change. Les preuves concernent le snapshot 2.1.5 ; elles ne qualifient pas la version 2.1.6. Aucune dépendance nouvelle n’est déduite de cette attribution.

| Identifiant technique | Réalisabilité | Avancement | Sources et limites |
|---|---|---|---|
| MAI11 — qualify-historical-bootstrap-2-1-5 | Sans objet après archivage ; source historique authentifiée et qualification globale 2.1.5 achevée | 4/4 tâches ; suite globale 2.1.5 isolée : Node 494/494 et Python 73/73, aucun échec ni saut. Le banc historique 33/33 est inclus dans Node ; archivage et STATISTICS.md vérifiés | [proposition](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/proposal.md), [tâches](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/tasks.md), [design](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/design.md), [qualification](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/QUALIFICATION.md), [statistiques](openspec/changes/archive/2026-10-28-qualify-historical-bootstrap-2-1-5/STATISTICS.md). Les compteurs documentaires et les essais locaux ne prouvent aucun déploiement. |

## 7. Incertitudes, anomalies et contrôles

### Limites conservées

- **L1 et L2 :** codes historiques préservés. Lors du relevé ACL, ils n’étaient pas reconnus. Le [correctif source ultérieur](openspec/changes/archive/2026-10-28-fix-monitor-historical-lot-codes/proposal.md) et le [contrat actualisé](openspec/specs/local-web-monitor/spec.md) les admettent exactement, en conservant les autres formats. La reconnaissance est vérifiée dans les tests source ; aucune activation d’un moniteur installé n’en est déduite.
- **Temporalité des propositions :** certaines archives contiennent « reste ouvert » ou « aucun archivage effectué ». Ces passages décrivent leur état lors de la rédaction. L’état ARCHIVÉ du registre décrit leur emplacement vérifié le 28 octobre 2026 ; aucun passage historique n’est réécrit pour effacer cette différence.
- **Métadonnées :** 40 archives possèdent .openspec.yaml ; 32 n’en possèdent pas. Les dates de création renseignées peuvent différer de la date du dossier. Le tri initial des codes utilise les chemins, pas une chronologie certifiée.
- **Designs :** 70 présents ; absents pour [CT03 — proposal.md](openspec/changes/archive/2026-09-15-allow-generic-controller-workspace/proposal.md) et [DIS05 — proposal.md](openspec/changes/archive/2026-10-15-align-cab-components-1-1-0/proposal.md). Aucun document reconstruit.
- **Statistiques :** 60 rapports STATISTICS.md présents ; 12 absents, pour les douze premières archives dans le tri des chemins (du 11 au 25 septembre 2026). ACL ne produit ni ne régénère ces rapports.
- **Propositions :** 35 sans titre de niveau 1, trois avec des sections de niveau 1 sans titre général : ajout de 38 titres autorisés. Les 34 autres titres reçoivent uniquement le préfixe validé, y compris les libellés génériques Proposal et Proposition. Les sections existantes des trois documents concernés sont conservées.
- **Hypothèses :** aucune hypothèse de dépendance supplémentaire utilisée pour une décision. Les effets runtime, la disponibilité présente et les gains de performance ne sont pas déduits des ratios ou de l’archivage.

### Vérifications historiques de l’application ACL

Les résultats documentaires sont à confronter aux artefacts effectifs ; les contrôles globaux OpenSpec couvrent le canon et les changes actifs, le contrôle --archived couvre les tâches d’archives. Ils ne requalifient pas les tests historiques. Les contrôles de contenu couvrent séparément les 72 annotations et leurs liens.

| Contrôle exécuté le 28 octobre 2026 | Résultat |
|---|---|
| Titres et préservation du contenu des propositions | 72/72 : retrait de la seule annotation restitue exactement le contenu préalable ; 38 ajouts et 34 préfixes |
| Registre et cartographie | 72 entrées uniques chacun ; concordance des codes, identifiants et titres ; aucune entrée sans code |
| Inventaire et tâches | 0 actif, 72 archives ; 597/597 ; ratios des 72 archives confirmés avec la fonction pure parseTasks du moniteur |
| Reconnaissance des codes | Fonction pure parseChangeTitle du moniteur : 70 nouveaux codes reconnus ; L1/L2 non reconnus conformément au contrat conservé |
| UTF-8 sans BOM et LF | 74/74 fichiers autorisés |
| Liens relatifs | 470 destinations locales vérifiées, toutes présentes et internes au projet ; aucun lien proposal.md# dans les sources examinées |
| Diagrammes Mermaid | 9 blocs, couverture des 72 codes ; structure du sous-ensemble généré, définitions et références des nœuds contrôlées ; cinq arêtes directes, aucun cycle |
| Parseur et rendu Mermaid | Non exécutés : mmdc, mermaid et mermaid-cli indisponibles localement ; aucune installation ni accès réseau |
| OpenSpec global standard | openspec validate --all --json --no-interactive : 15/15, zéro problème |
| OpenSpec global strict | openspec validate --all --strict --json --no-interactive : 15/15, zéro problème |
| Tâches des archives en strict | openspec validate --archived --strict --json --report findings --no-interactive : 72/72, zéro problème |
| Périmètre | 73 fichiers existants modifiés et un registre créé ; 855 autres fichiers de la base d’empreintes conservés, dont les tâches, deltas, canons et preuves historiques |
| Idempotence | Seconde préparation sans écriture : aucune annotation restante, aucun nouveau code ou doublon, registre et carte identiques à leur contenu attendu |

Les tests produit et constructions ne sont pas exécutés pour ces annotations documentaires. Aucun archivage, commit, publication, installation ou activation effectué. Les limites documentées ci-dessus restent applicables et ne sont pas des corrections fonctionnelles autorisées par ce plan.

<!-- SCM:fix-native-v2-pagination-and-preflight-2-1-5 -->
### Clôture SCM 2.1.5 — CT14

CT14 figure dans la vue « Contrôle et supervision ». Son titre porte le code attribué par CAB-ACL-R3 ; aucune renumérotation ni dépendance inter-change nouvelle.

| Identifiant technique | État documentaire | Avancement source | Sources et limites |
|---|---|---|---|
| CT14 — fix-native-v2-pagination-and-preflight-2-1-5 | ARCHIVÉ | 6/6 tâches cochées sur preuves | [proposition](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/proposal.md), [tâches](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/tasks.md), [preuves SCM](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/PREUVES-SCM.json), [statistiques](openspec/changes/archive/2026-10-28-fix-native-v2-pagination-and-preflight-2-1-5/STATISTICS.md). Qualification source, archivage et rapport vérifiés séparément ; aucun déploiement ni activation dans cette finalisation. |

Contrôles après archive : OpenSpec global standard et strict 15/15 chacun ; archives 74/74. Aucun autre candidat actif à engager ; le change de qualification historique demandé est suivi séparément. Les preuves natives enregistrées restent celles de la qualification antérieure, sans nouvelle génération fournisseur ni exécution de mandat métier.
<!-- /SCM:fix-native-v2-pagination-and-preflight-2-1-5 -->




<!-- SCM:fix-cab-shutdown-on-opencode-exit -->
### Clôture source SCM 2.1.6 — SUP10

Le nœud SUP10 figure dans la vue « Contrôle et supervision » et remplace le repère provisoire sans doublon. Son rattachement repose sur la surveillance de l’identité du serveur et la conservation des sessions et protections décrites dans la proposition et les deltas cab-process-lifecycle / persistent-job-supervision. Aucune dépendance inter-change nouvelle n’est inférée.

| Identifiant technique | État | Avancement | Sources et limites |
|---|---|---|---|
| SUP10 — fix-cab-shutdown-on-opencode-exit | ARCHIVÉ | 7/7 tâches cochées sur preuves | [proposition](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/proposal.md), [tâches](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/tasks.md), [conception](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/design.md). Détection, arrêt des processus, EOF MCP, distribution et horodatage du sceau qualifiés ; validation globale finale acquise : 513 tests Node, 74 Python et deux navigateurs. [Qualification](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/QUALIFICATION.md), [statistiques](openspec/changes/archive/2026-10-28-fix-cab-shutdown-on-opencode-exit/STATISTICS.md). Aucune installation ni activation. |

La frontière de qualification historique 2.1.5 est libérée ; ses sources de preuve sont conservées. Cette coordination n’est pas une dépendance fonctionnelle inter-change. ACL reste nécessaire pour attribuer un code ; aucune attribution ni réservation de code effectuée ici.

Attribution documentaire CAB-ACL-R5 : SUP10, sans modification des tâches ni de leurs preuves. Lors de CAB-ACL-R5, 6/7 cases ne prouvaient pas une qualification globale. La réalisation a depuis validé les 7/7 tâches sur les preuves finales ; l’archivage natif est effectué et les statistiques sont produites dans son dossier. Aucune installation ni activation n’est déduite de cette qualification. Avant toute poursuite, revérifier les prérequis natifs et les preuves du périmètre visé. ACL ne lance aucune session de développement.
<!-- /SCM:fix-cab-shutdown-on-opencode-exit -->

## 8. Légende

- **Code de lot :** repère documentaire unique ; L1/L2 historiques conservés ; les autres codes suivent leurs attributions datées dans le registre (CAB-ACL-R1 à CAB-ACL-R4). Aucun code de regroupement ajouté.
- **Ensemble :** appartenance à une responsabilité documentée ; les familles et capacités transverses ne démontrent aucune dépendance. Les identifiants E1 à E7 du premier diagramme servent uniquement à son dessin.
- **ARCHIVÉ :** présence vérifiée dans le dossier d’archives ; ne signifie ni service disponible, ni activation. Chaque nœud porte explicitement son état ; aucune couleur ne véhicule seule une information.
- **Cases cochées / total :** indicateur documentaire du tasks.md, pas pourcentage fonctionnel.
- **Fait documenté :** affirmation ou relation explicite d’une source liée ; **fait vérifié :** constat local daté ; **hypothèse à confirmer :** interprétation exclue d’une décision automatique.
- **SATISFAITE :** condition atteinte dans la portée et la phase indiquées ; **NON SATISFAITE :** condition manquante démontrée ; **NON VÉRIFIÉE :** preuve insuffisante pour conclure.
- **RÉALISABLE / PARTIELLEMENT RÉALISABLE / BLOQUÉ / À VÉRIFIER :** états destinés aux changes actifs selon les prérequis des unités visées ; non appliqués aux archives.
- **Livraison / activation :** distinctes du code, de la documentation, des validations et de l’archivage ; leur état actuel n’est pas vérifié par ACL.
- **Entrée provisoire « code non attribué » :** repère sans code ni réservation, à séparer des correspondances vérifiées ; aucune au relevé ACL ; l’entrée archivée provisoire est remplacée par OBS09 après CAB-ACL-R2 ; l’entrée provisoire est remplacée par CT14 après CAB-ACL-R3, puis archivée ; l’entrée archivée provisoire de qualification historique est remplacée par MAI11 après CAB-ACL-R4 ; l’entrée active 2.1.6 est remplacée par SUP10 après CAB-ACL-R5 ; `restore-approved-native-operations`, `reconcile-terminal-native-operations`, `correlate-running-codemode-validation` et `reconcile-running-codemode-validation` sont archivés sans code, attribution ultérieure par ACL.
- **Flèche dirigée : A → B signifie que A dépend de B.** La flèche part du dépendant et pointe vers son prérequis. Les libellés précisent la phase ; les références et coordinations sans dépendance sont présentées en tableau séparé.

### Actualisation SCM édition native et supervision — 29 octobre 2026

`fix-native-edit-and-supervisor-mandates` : ARCHIVÉ, **code non attribué**, cible source commune 2.1.10. Périmètre validé par le développeur ; édition native, supervision, adaptations V2 et priorité medium/high qualifiées ; Node 502 réussis/28 ignorés, Python 75/75, natif 1/1 ; archive vérifiée. [Proposition](openspec/changes/archive/2026-10-29-fix-native-edit-and-supervisor-mandates/proposal.md), [tâches](openspec/changes/archive/2026-10-29-fix-native-edit-and-supervisor-mandates/tasks.md). Aucune activation effectuée. Attribution ultérieure par ACL.

```mermaid
flowchart LR
    nativeEditMandate["fix-native-edit-and-supervisor-mandates<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class nativeEditMandate provisional
```

### Actualisation SCM directe — 29 octobre 2026

`fix-direct-native-mcp-error-recovery` : ARCHIVÉ, **code non attribué**, source 2.1.11 ; provenance directe et retry qualifiés sur banc isolé, pagination adaptative testée ; Node519 réussis/28 ignorés, Python75/75 et natif1/1 ; archive vérifiée. [Proposition](openspec/changes/archive/2026-10-29-fix-direct-native-mcp-error-recovery/proposal.md), [tâches](openspec/changes/archive/2026-10-29-fix-direct-native-mcp-error-recovery/tasks.md). Aucune activation ; attribution ACL ultérieure.

```mermaid
flowchart LR
    directRecovery["fix-direct-native-mcp-error-recovery<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class directRecovery provisional
```

### Actualisation SCM diagnostics — 29 octobre 2026

`fix-notification-admission-diagnostics` : ARCHIVÉ, **code non attribué**, source2.1.12. Sources qualifiées : Node520 réussis/28 ignorés, Python80/80, natif1/1 ; archive vérifiée ; activation CABU à suivre séparément. [Proposition](openspec/changes/archive/2026-10-29-fix-notification-admission-diagnostics/proposal.md), [tâches](openspec/changes/archive/2026-10-29-fix-notification-admission-diagnostics/tasks.md). CABU explicitement autorisé après clôture source et coordination ; attribution ACL ultérieure.

```mermaid
flowchart LR
    notificationDiagnostics["fix-notification-admission-diagnostics<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class notificationDiagnostics provisional
```

### Restitution sans effet — SCM 2.1.13

`release-unused-test-reservations` : ARCHIVÉ, **code non attribué**, 5/5 unités qualifiées ; Node534/28 ignorés, Python80/80, HTTP7/7, natif1/1 ; archive vérifiée ; aucune activation. [Proposition](openspec/changes/archive/2026-10-29-release-unused-test-reservations/proposal.md), [tâches](openspec/changes/archive/2026-10-29-release-unused-test-reservations/tasks.md). Attribution ACL ultérieure.

```mermaid
flowchart LR
    unusedTests["release-unused-test-reservations<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class unusedTests provisional
```

### Isolation MCP — SCM 2.1.14

`isolate-shared-mcp-location` : ARCHIVÉ, **code non attribué**, 5/5 unités qualifiées ; Node543/28 ignorés, Python80/80 et natif1/1 ; archive vérifiée, activation non réalisée. [Proposition](openspec/changes/archive/2026-10-30-isolate-shared-mcp-location/proposal.md), [tâches](openspec/changes/archive/2026-10-30-isolate-shared-mcp-location/tasks.md). Attribution ACL ultérieure.

```mermaid
flowchart LR
    mcpIsolation["isolate-shared-mcp-location<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class mcpIsolation provisional
```

### Récupération CABU — SCM2.1.15

`fix-cabu-startup-recovery` : ARCHIVÉ, **code non attribué**, 4/4 unités qualifiées, Node545/28 ignorés, Python80/80 et natif1/1 ; archive vérifiée, activation non confirmée. [Proposition](openspec/changes/archive/2026-10-30-fix-cabu-startup-recovery/proposal.md), [tâches](openspec/changes/archive/2026-10-30-fix-cabu-startup-recovery/tasks.md). Attribution ACL ultérieure.

```mermaid
flowchart LR
    cabuStartup["fix-cabu-startup-recovery<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class cabuStartup provisional
```

### Lecture du statut CABU — complément2.1.15

`fix-cabu-large-controller-status` : ARCHIVÉ, **code non attribué**, 3/3 unités qualifiées, Node548/28 ignorés, updater48/48 ; archive vérifiée. [Proposition](openspec/changes/archive/2026-10-30-fix-cabu-large-controller-status/proposal.md), [tâches](openspec/changes/archive/2026-10-30-fix-cabu-large-controller-status/tasks.md). Build2.1.15 corrigé, activation non confirmée ; attribution ACL ultérieure.

```mermaid
flowchart LR
    cabuStatus["fix-cabu-large-controller-status<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class cabuStatus provisional
```

### Diagnostics de décision — SCM2.1.16

`explain-decision-http-refusals` : ARCHIVÉ, **code non attribué**, 4/4 unités qualifiées ; Node560/28 ignorés, Python80/80 et natif1/1 ; archive vérifiée, activation suivie séparément. [Proposition](openspec/changes/archive/2026-10-30-explain-decision-http-refusals/proposal.md), [tâches](openspec/changes/archive/2026-10-30-explain-decision-http-refusals/tasks.md). Attribution ACL ultérieure.

```mermaid
flowchart LR
    decisionDiagnostics["explain-decision-http-refusals<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class decisionDiagnostics provisional
```

### Coordination des incidents — SCM2.1.17

`coordinate-cab-coding-incidents` : ARCHIVÉ, **code non attribué**, règle documentaire de signalement au chat « Correctif CAB - OC » et suivi jusqu’à CABU ; source qualifiée : Node560/28 ignorés, Python80/80, distribution32/32 ; activation vérifiée séparément. [Proposition](openspec/changes/archive/2026-10-30-coordinate-cab-coding-incidents/proposal.md), [tâches](openspec/changes/archive/2026-10-30-coordinate-cab-coding-incidents/tasks.md). Attribution ACL ultérieure.

```mermaid
flowchart LR
    incidentCoordination["coordinate-cab-coding-incidents<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class incidentCoordination provisional
```

### Entrées modèle explicites — SCM2.1.18

`reject-native-variant-model-input` : ARCHIVÉ, **code non attribué**, refus du champ natif variant dans les écritures client ; reasoning et lecture native conservés. [Proposition](openspec/changes/archive/2026-10-30-reject-native-variant-model-input/proposal.md), [tâches](openspec/changes/archive/2026-10-30-reject-native-variant-model-input/tasks.md). Source qualifiée : Node568/28 ignorés en deux groupes, Python80/80 et natif1/1 ; activation distincte. Attribution ACL ultérieure.

```mermaid
flowchart LR
    modelInput["reject-native-variant-model-input<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class modelInput provisional
```

### Transitions à chaud — SCM2.1.19

`support-hot-model-transitions` : ARCHIVÉ, **code non attribué**, raccord fournisseur V2 et transition du même job ; choix explicite libre, PLLM en son absence. [Proposition](openspec/changes/archive/2026-10-30-support-hot-model-transitions/proposal.md), [tâches](openspec/changes/archive/2026-10-30-support-hot-model-transitions/tasks.md). Source qualifiée : Node601/29 ignorés, Python80/80, natif2.2.0 exact2/2 ; activation distincte ; attribution ACL ultérieure.

```mermaid
flowchart LR
    hotModel["support-hot-model-transitions<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class hotModel provisional
```

### Continuité liée au compte — SCM2.1.20

`qualify-account-bound-history-continuity` : ARCHIVÉ — source2.1.20 qualifiée ; activation non déduite, **code non attribué**, lanceur par lien et qualification de la continuité historique Responses ; une limite native démontrée fait partie du livrable, sans réparation fictive. [Proposition](openspec/changes/archive/2026-10-30-qualify-account-bound-history-continuity/proposal.md), [tâches](openspec/changes/archive/2026-10-30-qualify-account-bound-history-continuity/tasks.md). Qualification et activation distinctes ; attribution ACL ultérieure.

```mermaid
flowchart LR
    historyContinuity["qualify-account-bound-history-continuity<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class historyContinuity provisional
```


### Projection portable du contexte — SCM2.1.21

`project-stale-context-on-model-transition` : ARCHIVÉ — source2.1.21 qualifiée ; activation non déduite, **code non attribué**, hook natif de projection après transition PLLM/compte. [Proposition](openspec/changes/archive/2026-10-30-project-stale-context-on-model-transition/proposal.md), [tâches](openspec/changes/archive/2026-10-30-project-stale-context-on-model-transition/tasks.md). Qualification source et reprise réelle distinctes ; attribution ACL ultérieure.

```mermaid
flowchart LR
    portableContext["project-stale-context-on-model-transition<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class portableContext provisional
```


### Entrée native exacte — SCM2.1.22

`bind-native-write-input-before-once` : ARCHIVÉ — source2.1.22 qualifiée ; activation non déduite, **code non attribué**, empreinte des arguments write/edit et garde avant once. [Proposition](openspec/changes/archive/2026-10-30-bind-native-write-input-before-once/proposal.md), [tâches](openspec/changes/archive/2026-10-30-bind-native-write-input-before-once/tasks.md). Qualification, publication et activation distinctes ; attribution ACL ultérieure.

```mermaid
flowchart LR
    nativeInput["bind-native-write-input-before-once<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class nativeInput provisional
```


### Readiness vide — SCM2.1.23

`qualify-empty-readiness-metadata-input` : ARCHIVÉ — source2.1.23 qualifiée ; activation non déduite, **code non attribué**, projection native de l’omission input du seul diagnostic readiness vide. [Proposition](openspec/changes/archive/2026-10-30-qualify-empty-readiness-metadata-input/proposal.md), [tâches](openspec/changes/archive/2026-10-30-qualify-empty-readiness-metadata-input/tasks.md). Qualification et activation distinctes ; attribution ACL ultérieure.

```mermaid
flowchart LR
    emptyReadiness["qualify-empty-readiness-metadata-input<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class emptyReadiness provisional
```


### Admission observée — SCM2.1.24

`expose-run-admission-state` : ARCHIVÉ — source2.1.24 qualifiée ; activation non déduite, **code non attribué**, instantanés d’admission et refus de transition explicites sans contournement. [Proposition](openspec/changes/archive/2026-10-30-expose-run-admission-state/proposal.md), [tâches](openspec/changes/archive/2026-10-30-expose-run-admission-state/tasks.md). Qualification et activation distinctes ; attribution ACL ultérieure.

```mermaid
flowchart LR
    admissionState["expose-run-admission-state<br/>code non attribué — ARCHIVÉ"]
    classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
    class admissionState provisional
```


### Transport shell scellé — SCM 2.1.25

`stage-exact-shell-payloads` : ARCHIVÉ — source 2.1.25 qualifiée, **code non attribué**. Corps Bash privé immuable, invocation courte, contrôle SHA256 et revue du corps ; décision, accès et once natifs conservés. [Proposition](openspec/changes/archive/2026-10-30-stage-exact-shell-payloads/proposal.md), [tâches](openspec/changes/archive/2026-10-30-stage-exact-shell-payloads/tasks.md), [qualification](openspec/changes/archive/2026-10-30-stage-exact-shell-payloads/QUALIFICATION.md). Publication et activation restent distinctes ; attribution ACL ultérieure.


### Incidents natifs et moniteur — SCM 2.1.26

`remediate-native-coding-and-monitor-incidents` : ARCHIVÉ — source 2.1.26 qualifiée, **code non attribué**. Projection compacte du registre, pannes de source explicites, helpers natifs et protocole de reprise sans assouplir les gardes. [Proposition](openspec/changes/archive/2026-10-30-remediate-native-coding-and-monitor-incidents/proposal.md), [tâches](openspec/changes/archive/2026-10-30-remediate-native-coding-and-monitor-incidents/tasks.md), [qualification](openspec/changes/archive/2026-10-30-remediate-native-coding-and-monitor-incidents/QUALIFICATION.md). Publication et activation distinctes ; attribution ACL ultérieure.


### Rangement et couleurs Web — SCM2.1.27

`fix-monitor-catalog-feedback-and-state-colors` : ARCHIVÉ — source2.1.27 qualifiée, **code non attribué**. Vue catalogue immédiate en Manuel sans rollback par lecture ancienne ; lignes BLOCKED bleues, DONE vertes, STOPPED orange. [Proposition](openspec/changes/archive/2026-10-30-fix-monitor-catalog-feedback-and-state-colors/proposal.md), [tâches](openspec/changes/archive/2026-10-30-fix-monitor-catalog-feedback-and-state-colors/tasks.md), [qualification](openspec/changes/archive/2026-10-30-fix-monitor-catalog-feedback-and-state-colors/QUALIFICATION.md). Publication et activation distinctes ; attribution ACL ultérieure.


### MCP pending et récupération — SCM2.1.28

`recover-cabu-pending-mcp` : ARCHIVÉ — source2.1.28 qualifiée, **code non attribué**. Attente bornée, reçuMCP_RECOVERY_REQUIRED et récupération globale explicitement liée avec intention durable unique ; PID/sessions/versions contrôlés. [Proposition](openspec/changes/archive/2026-10-30-recover-cabu-pending-mcp/proposal.md), [tâches](openspec/changes/archive/2026-10-30-recover-cabu-pending-mcp/tasks.md), [qualification](openspec/changes/archive/2026-10-30-recover-cabu-pending-mcp/QUALIFICATION.md). Publication et activation distinctes ; attribution ACL ultérieure.


### Permissions avant prévol — SCM2.1.29

`check-native-ask-before-preflight` : ARCHIVÉ — source2.1.29 qualifiée, **code non attribué**. Garde client requiredNativeAsk avant prompt, politique partagée sans changement et sortie explicite des deny de revue ; aucune restauration automatique. [Proposition](openspec/changes/archive/2026-10-30-check-native-ask-before-preflight/proposal.md), [tâches](openspec/changes/archive/2026-10-30-check-native-ask-before-preflight/tasks.md), [qualification](openspec/changes/archive/2026-10-30-check-native-ask-before-preflight/QUALIFICATION.md). Publication et activation distinctes ; attribution ACL ultérieure.


### Distribution du garde de permissions — SCM2.1.30

`close-monitor-permission-policy-distribution` : ARCHIVÉ — source2.1.30 qualifiée, **code non attribué**. Dépendance permission-policy incluse dans le moniteur et imports relatifs vérifiés par destination ; correction de livraison liée au29, sans changement de permissions. [Proposition](openspec/changes/archive/2026-10-30-close-monitor-permission-policy-distribution/proposal.md), [tâches](openspec/changes/archive/2026-10-30-close-monitor-permission-policy-distribution/tasks.md), [qualification](openspec/changes/archive/2026-10-30-close-monitor-permission-policy-distribution/QUALIFICATION.md). Publication et activation distinctes ; attribution ACL ultérieure.


### Rattachement après fin native — SCM 2.1.31

`fix-native-completion-before-attach` : ARCHIVÉ — source 2.1.31 qualifiée, **code non attribué**, attribution ACL ultérieure. [Proposition](openspec/changes/archive/2026-10-31-fix-native-completion-before-attach/proposal.md), [tâches](openspec/changes/archive/2026-10-31-fix-native-completion-before-attach/tasks.md). Validation source acquise ; publication et activation distinctes.


### Réattachement du plugin de contexte après arrêt — CAB 2.1.32

`rebind-portability-plugin-after-dead-pid` : ARCHIVÉ — CAB 2.1.32 qualifié, code non attribué, attribution ACL ultérieure. Un PID préparé mort permet le rattachement au processus courant en mémoire ; PID actif ou état inconnu restent bloquants. Tests ciblés, globaux et OpenCode privé réussis ; activation distincte selon CABU. [Proposition](openspec/changes/archive/2026-10-31-rebind-portability-plugin-after-dead-pid/proposal.md), [tâches](openspec/changes/archive/2026-10-31-rebind-portability-plugin-after-dead-pid/tasks.md).

## Présentation et maintenance documentaire
[simplify-cab-readme-and-maintenance-guidance](openspec/changes/archive/2026-11-07-simplify-cab-readme-and-maintenance-guidance/) : README courant sans historique et sérialisation des annotations documentée ; aucune modification fonctionnelle.

## Filtrage des validations en attente
[scope-pending-approval-list](openspec/changes/archive/2026-11-07-scope-pending-approval-list/) : filtre RUN/SID, pagination et conservation des contrôles d’expiration ; activation distincte de la qualification source.

## Permissions shell multi-ressources
[correlate-multiresource-native-shell](openspec/changes/archive/2026-11-07-correlate-multiresource-native-shell/) : identité native, couverture complète ordonnée et observation convergente, sans réponse implicite à une permission.

## Garde once des permissions décomposées
[guard-multiresource-native-once](openspec/changes/archive/2026-11-07-guard-multiresource-native-once/) : observation conservée, once interdite et rejet propriétaire préservé.

## Marqueur SGS du reçu courant
[clear-current-erasure-statistics-marker](openspec/changes/archive/2026-11-07-clear-current-erasure-statistics-marker/) : projection du marqueur éphémère de la transaction exacte, avec conservation des pairs et refus des références étrangères.

[guard-permission-receipt-erasure](openspec/changes/archive/2026-11-07-guard-permission-receipt-erasure/), code non attribué : protection de l'intégrité des reçus natifs pendant le nettoyage ; source et tests qualifiés, activation à vérifier séparément.

[close-treated-incidents-without-fix](openspec/changes/archive/2026-11-07-close-treated-incidents-without-fix/), code non attribué : réponse puis clôture et nettoyage individuel ou par lot de la file CCAB ; activation à vérifier séparément.

[scope-recovery-permission-receipt](openspec/changes/archive/2026-11-07-scope-recovery-permission-receipt/), code non attribué : preuve de rejet ciblée malgré des reçus étrangers illisibles ; activation et reprise du déclarant à vérifier séparément.

[resume-after-opencode-restart](openspec/changes/archive/2026-11-08-resume-after-opencode-restart/), code non attribué : continuité après redémarrage, prévol MCP, coordination CCAB et récupération qualifiée ; activation et reprise des déclarants à vérifier séparément.

[distinguish-absent-permission-receipt](openspec/changes/archive/2026-11-08-distinguish-absent-permission-receipt/), code non attribué : diagnostic distinct pour un reçu exact absent ; activation à vérifier séparément.

### Coordination des dépendances des sessions — 9 novembre 2026

`clarify-recovery-boundaries` : ARCHIVÉ, **code non attribué** ; 4/4 tâches,
19 tests ciblés et 444 tests contrôleur validés. Rapport individuel SGS produit ;
le couple global SGS incompatible est préservé. Aucune livraison ni activation
n'est déduite. [Archive](openspec/changes/archive/2026-11-09-clarify-recovery-boundaries/tasks.md).

`coordinate-project-coding-sessions` : ARCHIVÉ, **code non attribué** ; 7/7 tâches, qualification native isolée et validations source réussies. Rapport individuel SGS produit ; le couple SGS global incompatible est préservé. Aucune livraison ni activation établie ; l'adaptation des prompts relève de leur session propre. [Archive](openspec/changes/archive/2026-11-09-coordinate-project-coding-sessions/tasks.md). Attribution ultérieure par ACL.

```mermaid
flowchart LR
    coordinateSessions["coordinate-project-coding-sessions<br/>code non attribué — ARCHIVÉ"]
    classDef provisional stroke-dasharray: 4 4
    class coordinateSessions provisional
```

Révision documentaire2.7.1 autorisée après livraison2.7.0 : objectif canonique
external-test-execution complété,25/25spécifications strictes vérifiées ;
publication et activation2.7.1 à constater dans les reçus de livraison.

Delta SCM CAB3.0.0 : [migrate-cab-to-system-platform](openspec/changes/archive/2026-11-11-migrate-cab-to-system-platform/QUALIFICATION.md), code non attribué, archivé ; plateforme Debian/Django/PostgreSQL/TanStack/Electric, 13 tests Python et parcours réels qualifiés. Rapport individuel SGS produit ; CI/CD et activation CABU vérifiées séparément. Les autres changes restent ouverts.

[reconcile-archived-direct-mandates](openspec/changes/archive/2026-11-12-reconcile-archived-direct-mandates/), code non attribué : ARCHIVÉ, correctif SCM3.0.1 testé ; rapport individuel vérifié ; livraison et activation en attente.

[qualify-public-runtime-permissions](openspec/changes/archive/2026-11-12-qualify-public-runtime-permissions/), code non attribué : ARCHIVÉ, paquet3.0.2 : deux tests spécifiques et25combinés réussis, rapport vérifié ; livraison et activation en attente.

[finalize-debian-installation-cabu](openspec/changes/archive/2026-11-12-finalize-debian-installation-cabu/), code non attribué : ARCHIVÉ ; finalisation, extensions, écrans et migration qualifiés en fixture ; rapport individuel vérifié ; livraison et activation 3.0.3 à vérifier.

[correct-agent-routing-and-connections](openspec/changes/archive/2026-11-13-correct-agent-routing-and-connections/), code non attribué : SCM3.0.4 qualifié et archivé ; corrections Agents, transports et identifiants ; livraison DIU/activation à vérifier séparément.

[resolve-native-session-source](openspec/changes/archive/2026-11-13-resolve-native-session-source/), code non attribué : SCM3.0.5 qualifié et archivé ; découverte native publique ciblée ; livraison/activation à vérifier, aucun test DIU.

[attribute-statistics-to-change-intervals](openspec/changes/archive/2026-11-13-attribute-statistics-to-change-intervals/), code non attribué : SCM3.0.6 livrée/active ; correctif de qualification3.0.7 en cours : index du journal repris et gardes de fraîcheur, même change.

[delegate-statistics-to-cab-service](openspec/changes/archive/2026-11-13-delegate-statistics-to-cab-service/), code non attribué : SCM CAB3.1.0 en cours, fichiers locaux maîtres et projection/génération de service.

## Accueil projet — SCM du 13 novembre 2026

[add-project-home-and-env-sync](openspec/changes/archive/2026-11-13-add-project-home-and-env-sync/), code non attribué : ARCHIVÉ.
Instantané public project.env dans projects, accueil et sessions séparés,
projection Electric dédiée ; 26 tests Python, bootstrap neuf et parcours
Chromium/Firefox validés le 13 novembre 2026. Livraison et activation distinctes.
Aucune dépendance à un autre change actif ; socle system-platform existant.

## Mise à jour autonome — 13 novembre 2026

[align-packaged-integration-versions](openspec/changes/archive/2026-11-13-align-packaged-integration-versions/), code non attribué, ARCHIVÉ.
Versions3.2.1, précontrôle, MCP autonome, cache quotidien et page administrative.
Prérequis : plateforme système existante ; pas de dépendance à un change actif.
Qualification sources :55tests Python et Chromium/Firefox validés.
Livraison et activation sont vérifiées séparément, sans preuve déduite du code.

## Surveillance Git récursive — change archivé

`monitor-project-git-recursively` : code non attribué ; surveillance inotify, file d’analyse globale et délais en base. Archivage et validations ciblées réalisés ; livraison CI/CD distincte. Voir `openspec/changes/archive/2026-11-16-monitor-project-git-recursively`.

- `manage-project-versioning-and-track-change-stages` — change archivé, code non attribué. Politique de version de 1 à 7, adaptation Git locale, accusé Version, cycle à douze étapes et mesures par change. Qualification ciblée effectuée. La publication, l’activation et la vérification native sont suivies par les reçus CAB. [Proposition](openspec/changes/archive/2026-11-21-manage-project-versioning-and-track-change-stages/proposal.md).

- `recover-cicdf-statistics-index-conflict` — archivé, code non attribué. Reprise du commit CICDF sur le même reçu lorsque seuls les rapports CAB attestés ont modifié l’index partagé. [Proposition](openspec/changes/archive/2026-11-21-recover-cicdf-statistics-index-conflict/proposal.md).

- `recover-retired-statistics-publication` — archivé, code non attribué. Réconciliation d’un rapport retiré sur preuves avec conservation des rapports acquis. [Proposition](openspec/changes/archive/2026-11-21-recover-retired-statistics-publication/proposal.md).

## Réglages des projets dans DevOps

[move-project-settings-to-devops](openspec/changes/archive/2026-12-22-move-project-settings-to-devops/), code non attribué.
Le delta déplace les réglages POSIX et la licence vers `/devops/projects`,
redirige l’ancienne adresse et retire l’interface des associations Web–Codex.
La validation OpenSpec et la recette Chromium en atelier sont attestées
par les reçus CAB 3245 et 3248.

## Apparence d’Administration

[`configure-project-licence`](openspec/changes/archive/2026-12-16-configure-project-licence/proposal.md) — archivé, code non attribué.
Le bloc Configuration présente les licences du projet après l’État et reprend
l’overview pleine page du catalogue. L’éditeur utilise la projection PostgreSQL
du catalogue et hérite de la préférence de CAB en l’absence de choix explicite.

`configure-project-default-license` — code non attribué.
DevOps → Projets regroupe les chemins et la licence à gauche et
les identités POSIX à droite. La préférence PostgreSQL reprend les
licences de la projection du catalogue Forgejo et s’initialise à WTFPL.
Les preuves de validation et de publication sont portées par le change et
le RUN CAB associé.

[`consolidate-administration-appearance`](openspec/changes/archive/2026-12-12-consolidate-administration-appearance/), code non attribué.
L’exigence d’apparence consolide les règles issues des archives, et le
titre principal a été retiré du portail actif par TED. Le change reprend
les tâches et le rapport historiques de la typographie des binaires,
requalifiés par la recette Chromium à quatre largeurs.

## Catalogue Actions CAB

[`select-single-action-in-administration-export`](openspec/changes/archive/2026-12-15-select-single-action-in-administration-export/), code non attribué.
Administration permet de choisir indépendamment chaque référentiel ou un
document précis pour les prompts et les mandats.

[`move-export-to-administration-and-add-templates`](openspec/changes/archive/2026-12-15-move-export-to-administration-and-add-templates/),
code non attribué. Administration regroupe trois familles d’export. La liste
Modèles permet l’export d’un fichier ou des sept modèles exportables. Les
licences restent gérées dans CAB.

[`refine-forgejo-license-catalog`](openspec/changes/archive/2026-12-16-refine-forgejo-license-catalog/),
code non attribué. Le catalogue stocke les 776 empreintes SHA-256 en
PostgreSQL et présente les dates historiques sourcées. Le texte des licences
occupe la hauteur disponible de l’overview. La recette archivée couvre le
graphe Django, PostgreSQL, Chromium et Firefox. La publication et l’activation
suivent les reçus CAB.

[`consolidate-actions-appearance`](openspec/changes/archive/2026-12-11-consolidate-actions-appearance/), code non attribué.
L’exigence d’apparence du catalogue rassemble les sept archives de
présentation. Le titre principal de l’accueil a été retiré sur le portail
CAB actif et la source vérifiée a été reportée par TED.


[show-action-section-headings](openspec/changes/archive/2026-12-03-show-action-section-headings/), code non attribué. Change archivé le 3 décembre 2026 après qualification des titres, de l’annulation et de la sauvegarde dans Chromium et Firefox. La publication et l’activation suivent les reçus CAB.

Le change `open-action-export-in-nautilus` reprend les destinations
distinctes de l’export et leur conservation dans PostgreSQL. Il porte
l’ouverture de chaque dossier dans Nautilus. La provenance du change
`configure-action-export-destinations` est conservée avec les rapports
historiques. La qualification, le retrait et la mise en service suivent
les reçus CAB.

[purge-action-catalog-trash](openspec/changes/archive/2026-12-01-purge-action-catalog-trash/)
réunit le cycle de vie du catalogue, l’export et la corbeille réversible,
la distribution PROMPT, la purge confirmée et les intégrations des mandats.
Il protège les mandats système et retire TED du corpus CAB. La provenance
relie les sept tâches reprises à leurs RUN, preuves et rapports SGS.
La livraison, l’activation et les retraits suivent leurs reçus CAB.

Le change `add-action-catalog` relie l’import des référentiels Markdown,
leur projection en base, la navigation Actions et la conservation des révisions
avec le RUN. Ses tâches précisent les contrôles avant publication et activation.

[standardize-cab-run-mandate](openspec/changes/archive/2026-12-10-standardize-cab-run-mandate/),
code non attribué. Le change rend systématique la révision du mandat CAB
dans les nouveaux RUN et documente les parcours du catalogue. Le RUN
`SCM-STANDARDIZE-CAB-RUN-MANDATE-20261210` porte la qualification.

[require-explicit-scm-publication-and-delivery](openspec/changes/archive/2026-12-10-require-explicit-scm-publication-and-delivery/),
code non attribué. Ce change aligne les autorisations de SCM et SCMP sur le
défaut local et actualise les révisions officielles du catalogue.

Le change `refine-action-catalog-navigation` couvre le menu dans le corps, les
fiches et la création sur des routes dédiées ainsi que la projection des
versions Markdown dans PostgreSQL et leur synchronisation Electric.

Le change `edit-action-catalog-markdown` aligne les tableaux Actions sur les
Sessions et ajoute l’édition des métadonnées et du Markdown par section.

[complete-action-catalog-counts-and-full-editor](openspec/changes/archive/2026-11-30-complete-action-catalog-counts-and-full-editor/),
code non attribué. Le change archivé ajoute les compteurs PostgreSQL actualisés
via Electric et l’éditeur du Markdown intégral. La qualification du 30 novembre
2026 couvre PostgreSQL, Electric, Chromium et Firefox. Le RUN
`SCM-ACTION-CATALOG-20261130` porte les reçus de publication et d’activation.

## Parcours et état du projet

[initialize-project-state-from-evidence](openspec/changes/archive/2026-12-11-initialize-project-state-from-evidence/),
code non attribué. Change archivé le 11 décembre 2026 après dix essais en atelier
et validation OpenSpec stricte du delta. Le RUN
SCM-PROJECT-STATE-INITIALIZATION-20261211 porte les reçus de qualification
et le suivi de la livraison et de l’activation.

[show-distinct-publications-by-project-logos](openspec/changes/archive/2026-12-08-consolidate-project-state-overview-counters/historique/2026-12-08-show-distinct-publications-by-project-logos/proposal.md),
code non attribué. Change archivé après qualification de l’inventaire courant
dédupliqué et du rendu près des logos. Le RUN
`SCM-PUBLICATION-LOGO-COUNTS-20261208` porte la livraison et l’activation.

[count-distinct-package-versions-across-forges](openspec/changes/archive/2026-12-08-consolidate-project-state-overview-counters/historique/2026-12-08-count-distinct-package-versions-across-forges/proposal.md),
code non attribué. Change archivé après qualification du comptage des
paquets distincts. Le RUN `SCM-UNIQUE-PACKAGE-COUNTS-20261208` porte la
livraison et l’activation.

[ship-project-overview-counters-in-cab-package](openspec/changes/archive/2026-12-08-consolidate-project-state-overview-counters/historique/2026-12-07-ship-project-overview-counters-in-cab-package/proposal.md),
code non attribué. Change archivé après qualification du paquet à livrer.
Le RUN `CICDF-PACKAGE-PROJECT-OVERVIEW-20261207` porte publication,
activation et vérification.

[show-project-state-overview-counters](openspec/changes/archive/2026-12-08-consolidate-project-state-overview-counters/historique/2026-12-07-show-project-state-overview-counters/proposal.md),
code non attribué. Change archivé après qualification dans Chromium.
Le RUN `TED-PROJECT-STATE-COUNTERS-20261207` porte la publication Git.

[bind-historical-github-package-targets](openspec/changes/archive/2026-12-07-bind-historical-github-package-targets/),
code non attribué. Change archivé après qualification du rattachement
historique. Le RUN `SCM-HISTORICAL-GITHUB-PACKAGE-TARGET-20261207` porte la
livraison et l’activation.

[bind-package-receipts-to-forge-branch](openspec/changes/archive/2026-12-07-bind-package-receipts-to-forge-branch/),
code non attribué. Change archivé après qualification de la lecture de la
branche. Le RUN `SCM-PACKAGE-RECEIPT-BRANCH-20261207` porte la livraison et
l’activation.

[count-verified-package-publication-receipts](openspec/changes/archive/2026-12-07-count-verified-package-publication-receipts/),
code non attribué. Archivage du 7 décembre 2026 après qualification des reçus
et des inventaires des forges. Le RUN `SCM-PACKAGE-RECEIPT-COUNTS-20261207`
porte les reçus de livraison et d’activation.

[derive-monotonic-project-state](openspec/changes/archive/2026-12-07-derive-monotonic-project-state/),
code non attribué. Archivage du 7 décembre 2026 après qualification des
compteurs et de la non-régression sous PostgreSQL. Le RUN
`SCM-PROJECT-STATE-PROGRESSION-20261207` porte la livraison et l’activation.

[reevaluate-and-transition-project-state](openspec/changes/archive/2026-12-07-reevaluate-and-transition-project-state/),
code non attribué. Archivage du 7 décembre 2026 après qualification des
transitions sous PostgreSQL et des révisions de prompts. Le RUN
`SCM-PROJECT-STATE-TRANSITIONS-20261207` porte les reçus de livraison et d’activation.

[add-project-intention-prompt-and-orientation](openspec/changes/archive/2026-12-07-add-project-intention-prompt-and-orientation/),
code non attribué. Archivage du 7 décembre 2026 après qualification des sept
prompts et de la mise à jour des catalogues. Le RUN
`SCM-PROJECT-LIFECYCLE-PROMPTS-20261207` porte les reçus de livraison et d’activation.

[add-project-lifecycle-state](openspec/changes/archive/2026-12-07-add-project-lifecycle-state/),
code non attribué. Change archivé le 7 décembre 2026 après qualification
PostgreSQL, Electric et Chromium. Le RUN `SCM-PROJECT-STATE-20261207` porte
les reçus de publication et d’activation.

## Distribution des modèles de projet

[distribute-project-templates](openspec/changes/archive/2026-12-03-distribute-project-templates/), code non attribué. Change archivé le 3 décembre 2026 après validation de la recette Debian et de l’identité des quatre modèles du projet `template` dans `/usr/share/cab/templates/`.

## Versionnage et publication Git des RUN

[preserve-current-version-target-under-git-nv](openspec/changes/archive/2026-12-22-preserve-current-version-target-under-git-nv/), code non attribué. Correctif CCAB de la cible de version redondante sous Git NV et de la reprise du RUN qualifié après une avance de CAB. La livraison, l’activation et le retour déclarant suivent les reçus correspondants.

[preserve-version-without-publication](openspec/changes/archive/2026-12-11-preserve-version-without-publication/),
code non attribué. Le change consigne la conservation sans publication
autorisée et borne TED à un contrôle de version avant report.

[Change de remplacement](openspec/changes/archive/2026-12-04-consolidate-run-versioning-and-git-publication/),
code non attribué. Il reprend le versionnage du RUN, le mandat NV et la
publication Git par GIT et GITF. Les deux archives du 4 décembre, leurs huit
tâches et leurs preuves historiques sont référencées dans la
[provenance](openspec/changes/archive/2026-12-04-consolidate-run-versioning-and-git-publication/historique/PROVENANCE.md).
Les reçus CAB établissent les retraits, la livraison et l'activation.

## Résolution des prompts CAB

[Corpus des prompts CAB](openspec/changes/archive/2026-12-04-remove-devops-references-from-cab-prompts/),
code non attribué. Les références entre procédures passent par le catalogue
Actions. La référence distribuée de coordination porte le chargement du
cadrage codeur. L’index énumère uniquement les prompts disponibles.
Contrôles du corpus et mise à niveau du catalogue validés localement. La
publication Git et l’activation du catalogue sur l’hôte suivent leurs preuves.

## Réactualisation des sessions

[refresh-coding-session-evidence](openspec/changes/archive/2026-12-11-refresh-coding-session-evidence/), code non attribué. Vérifications OpenSpec, PostgreSQL, TypeScript, Vite et Chromium réussies. Rapprochement de l’index 603 et lecture des sessions archivées. Livraison et activation suivent leurs reçus CAB.

[recover-published-tasks-from-related-run](openspec/changes/archive/2026-12-11-recover-published-tasks-from-related-run/), code non attribué. Rapprocher les tâches d’un RUN clôturé avec l’archive vérifiée du même change.


[Variables de publication de CODING_RULES.md](openspec/changes/archive/2026-12-14-configure-coding-rules-publication-variables/), code non attribué. Change archivé le 14 décembre 2026 après qualification TED Web et PostgreSQL. La publication Git suit son reçu CAB.

## Reprise après projection du worktree

[clean-orphaned-private-worktree-on-run-deletion](openspec/changes/archive/2026-12-20-clean-orphaned-private-worktree-on-run-deletion/), code non attribué. Retrait sur preuves du worktree privé lors de la suppression d’un RUN, avec reprise à partir du reçu.

[resume-attested-partial-git-publication](openspec/changes/archive/2026-12-20-resume-attested-partial-git-publication/), code non attribué. Reprise d’une publication Git NV après confirmation d’une partie des forges, avec retries de projection bornés.

[recover-interrupted-scoped-worktree-retirement](openspec/changes/archive/2026-12-20-recover-interrupted-scoped-worktree-retirement/), code non attribué. Reprise bornée du retrait après deadlock et rapprochement du même reçu avant effets de forge.

`recover-postcommit-worktree-projection` — code non attribué.
CAB rapproche la preuve de projection locale retenue et le reçu du même
commit avant de reprendre une publication Git NV. Le change complète le
scénario d’interruption du worker archivé le 14 décembre 2026.

[resume-git-nv-on-attested-local-preimages](openspec/changes/archive/2026-12-23-resume-git-nv-on-attested-local-preimages/), code non attribué. Change archivé. Correctif CCAB de la reprise GIT sous NV sur préimages attestées. Le reçu 589 a été vérifié en lecture seule avec le candidat. OpenSpec strict et six essais ont réussi. La livraison et l’activation suivent les reçus CAB.

## Reprise versionnée sur une préimage importée

`recover-versioned-worktree-retirement` — code non attribué.
La qualification couvre la restitution du worktree après une livraison
précédente attestée et le maintien du commit, du tag et du reçu CICD.
