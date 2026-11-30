# Validation documentaire — 9 novembre 2026

## Périmètre et preuves

Change `apply-coding-change-decision-method`, code non attribué.
Méthode, spécification et réalisation documentaire ; aucune session LLM de recette,
aucun agent délégué, test applicatif, navigateur ou projet consommateur exécuté.
La revue examine les prescriptions et leur cohérence ; elle ne mesure pas le
comportement réel d’un modèle. Aucune propagation consommateur réalisée.

## Douze cas contrôlés

| Cas | Décision attendue et prescription vérifiée | Source |
|---|---|---|
| A développable avec trois dépendances futures, B bloqué maintenant | A reste préférable dans un mandat compatible ; finalisation distincte | SCM — méthode, classement |
| Service absent avec contrat adopté | Code et contrôles locaux possibles ; intégration réelle en attente | SCM — méthode et portée opérationnelle |
| Comportement essentiel indécis | Investigation ciblée ; aucun contrat inventé | SCM — contrat utilisable |
| Optimisation future hors critères | Aucun prérequis courant ; aucune obligation future inventée | SCM — relation sans critère consommateur |
| Mock sans contrat adopté | Le mock ne prouve pas le contrat | SCM — contrat utilisable |
| Contrat partiel couvrant les critères locaux | Ne pas exiger les comportements hors unité | SCM — éléments consommés par l’unité |
| Permission absente ou réservation exclusive | Barrière préservée pour l’opération concernée | SCM — contraintes impératives |
| Deux candidats admissibles sous ISM | Validation explicite de sélection multiple conservée | ISM — JOB |
| CISMP sans choix pause/arrêt | Aucune branche choisie par ACSP | ACSP — clôture différée |
| SCMP avec prérequis interne traitable | Traitement sous mandat ; pas de clôture automatique | ACSP — clôture différée |
| Parent ACSP inconnu | Clarification de la seule frontière terminale | ACSP — clôture différée |
| Partie locale achevée, critère global manquant | Preuves conservées et tâche globale ouverte | SCM — portée opérationnelle |

Les assertions Python en mémoire ont vérifié les passages correspondants,
les onze incréments exacts par rapport à HEAD, dix renvois vers la source
unique, les cinq classifications conservées, l’exclusion SCMP côté ACSP,
le retrait des deux consignes de clôture automatique, les validations de
preuves par l’orchestrateur, le périmètre et UTF-8/LF. Ce sont des contrôles
structurels et une revue de cas, pas douze exécutions de sessions de codage.

## Versions des prompts

| Prompt | Avant | Après |
|---|---|---|
| SCM | 0.5 | 0.6 |
| SCMP | 0.5 | 0.6 |
| CISM | 0.7 | 0.8 |
| CISMP | 0.8 | 0.9 |
| ISM | 0.6 | 0.7 |
| ISMP | 0.7 | 0.8 |
| ACSP | 0.6 | 0.7 |
| SPCM | 0.4 | 0.5 |
| SPCMP | 0.4 | 0.5 |
| ACL | 0.11 | 0.12 |
| RDB | 0.2 | 0.3 |

## Validations exécutées

- OpenSpec strict ciblé initial : échec sur quatre exigences ajoutées trop longues.
  Les corps ont été condensés en conservant conception et scénarios ; relance réussie.
- OpenSpec global strict : neuf éléments réussis, zéro échec.
- Contrôles ciblés puis transversaux Python en mémoire : réussis.
- Validation finale documentaire : 25 fichiers UTF-8/LF, dix-sept nouveaux liens
  locaux et ancres, absence de motifs de secrets dans les ajouts : réussi.
- `git diff --check` : réussi.
- Canon comparé à HEAD avant synchronisation : identique ; SHA-256
  1bbb779c4b76238dc7b5658e08e110c7dd5b36b89a90f30621f69039d9ea2eaf.
- Revue du diff : onze prompts, huit cadrages/suivis et seul nouveau change ;
  deux changes préexistants et anciennes archives préservés.
- Éligibilité : critères documentaires prouvés ; seules les sept tâches
  préalables seront cochées. Archivage, rapport et nettoyage ont leurs gates
  de preuve après effet, sans tâche circulaire cochée avant exécution.
- Validations finales OpenSpec ciblée et globale strictes : réussies (9/9 avant archive).
- Archivage réussi : `2026-11-09-apply-coding-change-decision-method`.
  Quatre exigences ajoutées, une modifiée, dix-huit préexistantes identiques ;
  sept tâches préalables prouvées. Ancien chemin absent, dossier archivé présent.
- Comparaison des corps après archivage : première assertion non concluante
  à cause d’un parseur de titres trop large ; expression corrigée, comparaison réussie.
- Carte et registre amendés vers l’archive sans attribution de code.
- Rapport SGS individuel créé et relu : six sections, totaux OpenSpec 6 succès
  et 2 échecs historiques, sept tâches ; aucun candidat .sgs-candidate restant.
- DELTA global tenté par le moteur : refus « Schéma de registre incompatible ;
  SGS manuel requis ». Couple et transactions préservés, aucune reconstruction.
- Freeze puis finalize directs : `direct-tracking-unavailable` ; nettoyage
  de la liaison non vérifiable, aucun état privé lu ni purge forcée.
- Aucun BLOCKER.md/BLOCKERS.md propre au change ; aucun nettoyage métier requis.
- Livraison DIU : à constater séparément après réconciliation finale.

## Matrice documentaire

| Document | État et justification |
|---|---|
| AGENTS.md | Inchangé : priorités, permissions et règles de sécurité préservées |
| PROJECT.md | Mis à jour : rôle de la méthode et héritage du parent |
| TECHNICAL.md | Mis à jour : source commune et classement par phase |
| BUILD.md | Mis à jour : contrôles et limites de la qualification |
| DEVOPS.md | Inchangé : chemins et environnement sans changement nécessaire |
| DEVELOPMENT_MAP.md | Amendement ciblé de ce seul change et de ses preuves |
| README.md | Mis à jour : résumé et référence à la méthode |
| CHANGELOG.md | Entrée 1.0.13 avec les onze versions |
| INDEX.md | Mis à jour : méthode commune et portée de la classification |
| openspec/BATCH_CODES.md | Entrée provisoire sans allocation de code |
| Canon de coordination | Synchronisé : quatre ajouts, une modification et dix-huit exigences préservées |

## Suivi et livraison

Session directe Codex, sans orchestrateur ni OpenCode. SGS 2.5.0 vérifié ;
blank() initialisé. Session native : 01a1c12c-0c30-7f10-8388-9b7fcbb37a94.
RUN : SCM-prompts-decision-20261109. Enregistrement direct : binding créé,
registration/source queued ; moniteur indisponible pour version de template
invalide. Aucun affichage effectif du moniteur n’est annoncé.
Le rapport individuel reste obligatoire ; DELTA global ne permet aucune
reconstruction. Réconciliation freeze/finalize à constater séparément.

Inventaire initial propre sur main. Aucune modification préexistante à inclure.
Livraison cible : DIU prompts 1.0.13, après archivage et rapports vérifiés.
Root non interactif vérifié. La commande prévue et ses effets de publication
restent à exécuter et vérifier ; aucun succès distant n’est déduit des contrôles.

## Correction de validation après synchronisation

Le strict global après archive a détecté le corps trop long de l’exigence
modifiée (non signalé par le strict du delta). Le corps est condensé à moins
de 500 caractères, dans le canon et le delta de cette seule archive, sans
changer les trois scénarios ni réarchiver. La revalidation reste nécessaire.
Le gel direct a échoué : `direct-tracking-unavailable` ; aucune télémétrie
native exhaustive ni nettoyage réussi n’est annoncé.

## État final avant livraison

Le canon corrigé passe le strict ciblé et le global strict : huit éléments
réussis, zéro échec. Les neuf éléments avant archivage incluaient ce change
actif ; son retrait explique les huit éléments actuels, sans perte de capacité.
La première génération SGS a refusé des libellés modèle/raisonnement null ;
les valeurs N/A compatibles ont permis la création, sans métrique inventée.
Le rapport individuel et la tentative DELTA sont vérifiés séparément.
Mandater SGS.md pour reconstruire le global incompatible ; cette limite seule
ne bloque pas la livraison. Les données de suivi direct éventuellement en
attente restent préservées, sans annoncer leur effacement.

Tête GitHub main vérifiée par le plugin connecté avant livraison :
`cdf7e43683812d07f5487dc9682c75b45b53272a`, identique à HEAD local.
CI/CD explicitement demandée via DIU ; aucun cycle de publication API parallèle.
Projet TEXT, Docker et paquet Debian désactivés ; aucune construction
applicative ou publication d’artefact attendue. Configuration Git essentielle
présente vérifiée sans restitution des valeurs sensibles. Effets DIU examinés :
version racine par workflow autorisé, commit/tag puis publications configurées ;
aucune régénération de cadrage nécessaire dans la branche de configuration valide.
