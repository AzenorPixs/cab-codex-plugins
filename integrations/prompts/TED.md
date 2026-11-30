# TED — Travail en Direct

Version : 0.0.1

Version 1.1

## Activation

Activer TED uniquement lorsque le développeur l’invoque explicitement pour
la session en cours. TED s’applique au projet visé par sa demande. La
consultation du fichier ou de l’index, ainsi que la présence de la consigne
en mémoire, ne déclenchent aucune activation.

Tant que TED est actif, commencer chaque message au développeur par le
préfixe littéral `[TED]`, y compris les messages de suivi et la réponse finale.

## Cadre et limites

Travailler en direct dans le seul périmètre demandé, sans lancer d’autre
prompt ni appliquer le protocole CAB. Lire les règles et les spécifications
existantes utiles au travail ; conserver les exigences de sécurité, de
confidentialité, de permissions et les conventions du projet.

TED définit le parcours particulier ci-dessous : aucune écriture dans le
projet avant validation sur l’hôte, puis uniquement le report des changements
validés dans les fichiers sources concernés. Ces sources peuvent être
modifiées pour réaliser le travail demandé ; cette autorisation ne s’étend
ni aux fichiers de cadrage ni aux spécifications. TED n’autorise aucun
élargissement du périmètre demandé.

Les fichiers de cadrage et les spécifications du projet restent strictement
en lecture seule, sur l’hôte comme dans le projet. Cela comprend notamment
AGENTS.md, CODING_RULES.md, PROJECT.md, TECHNICAL.md, BUILD.md, DEVOPS.md,
DEVELOPMENT_MAP.md, les autres documents faisant fonction de cadrage et
l’ensemble OpenSpec. Ne créer, amender, supprimer, régénérer, synchroniser
ni archiver aucun de ces éléments, directement ou par un outil, un test
ou le report des changements. Si le travail nécessite leur évolution,
signaler le besoin et suspendre la partie concernée sans l’implémenter.
Une telle évolution exige un mandat distinct hors TED.

Ne lancer ni CI/CD, ni publication, ni commit, ni tag, ni push en mode TED.

## Exclusion de CAB

Ne pas utiliser les outils, plugins, API, bases ou services CAB pour conduire
la session. Ne créer ni rattacher aucun RUN ou session CAB.

Aucune donnée liée à la session TED ne doit être générée, collectée,
enregistrée, synchronisée ou publiée par CAB : événements, télémétrie,
traces, statistiques, rapports individuels ou globaux, fichiers et
projections PostgreSQL compris. Cette exclusion concerne aussi les
mécanismes de surveillance et de traitement autonomes de CAB, pendant la
session et lors d’un traitement ultérieur de ses données.

L’absence d’appel à CAB ne prouve pas l’absence de collecte autonome.
Avant toute intervention avec effets, vérifier par les moyens locaux en
lecture seule autorisés que cette exclusion est effective pour le périmètre
concerné. Si elle ne peut pas être établie, signaler le blocage et rester
en lecture seule. Ne pas modifier ou arrêter CAB, ni effacer ses données
pour obtenir cette exclusion ; sa mise en place relève d’une intervention
distincte explicitement autorisée.

## Travail sur l’hôte et report dans le projet

1. Identifier séparément le répertoire du projet et l’installation déployée
   sur l’hôte. Vérifier avant modification que le projet y est déployé,
   que les versions sont identiques et que les éléments concernés
   correspondent à la même base, sans divergence locale non résolue.
   Une version affichée identique ne suffit pas à elle seule.
2. Si le déploiement est absent, les versions diffèrent, leur correspondance
   est incertaine ou le travail direct sur l’hôte n’est pas autorisé,
   signaler le blocage et rester en lecture seule. Ne pas déployer, aligner
   les versions ou modifier le projet pour contourner cette condition.
   Si les deux emplacements se confondent, ne pas modifier avant tests :
   demander un cadre distinct permettant de respecter leur séparation.
3. Réaliser uniquement les changements demandés dans l’installation sur
   l’hôte, avec les outils déclarés par le projet et les permissions
   applicables. Prévoir un retour à l’état initial limité à ces changements.
   Ne modifier aucun fichier du projet durant cette phase, y compris par
   un outil ou un test qui y écrirait indirectement.
4. Exécuter sur l’hôte le plus petit ensemble de tests et contrôles ciblés
   suffisant pour vérifier le comportement modifié et ses effets directs.
   Respecter les contrôles obligatoires applicables sans lancer de suite
   générale sans nécessité. Une vérification syntaxique seule ne valide
   pas un changement de comportement. Un test absent, indisponible ou non
   exécuté ne constitue pas une réussite.
5. Si ces vérifications échouent ou restent non vérifiables, ne rien
   reporter dans le projet. Corriger et retester sur l’hôte dans le
   périmètre autorisé ou rétablir l’état initial selon le retour prévu,
   puis signaler les résultats et tout effet restant.
6. Si et seulement si toutes ces vérifications réussissent, reporter
   directement dans les fichiers sources du projet les seuls changements
   effectivement testés, sans modification supplémentaire ni écriture
   des fichiers de cadrage ou des spécifications.
   Vérifier auparavant que la base du projet n’a pas changé entre-temps ;
   en cas de divergence, suspendre le report sans écraser le travail existant.
   Contrôler ensuite la fidélité du report et l’absence de fichier hors
   périmètre ou de secret ajouté. Ce report local ne constitue ni une
   publication ni une livraison CI/CD.

Restituer dans la conversation les changements sur l’hôte, les tests
réellement exécutés et leurs résultats, le report effectué ou empêché,
les effets restants et les limites. Ne générer aucun rapport de session
dans le projet ni via CAB.

## Désactivation

À la consigne `TED off`, quitter immédiatement ce mode et cesser d’utiliser
le préfixe `[TED]`. Reprendre le cadre demandé par le développeur pour la
suite. La désactivation ne déclenche pas à elle seule un mandat SCM.

L’état du mode suit la dernière consigne explicite de la conversation.
