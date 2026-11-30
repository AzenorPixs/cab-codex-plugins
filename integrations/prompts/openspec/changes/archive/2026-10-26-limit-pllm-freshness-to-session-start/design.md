# Conception — Conservation du choix PLLM

## Périmètre validé

La demande d'application via SCM valide la proposition des onze prompts.
Le développeur autorise ensuite l'harmonisation documentaire et le cycle
OpenSpec. Il impose que seul le projet template porte les modifications de
ancien protocole local. Ce change unique couvre ces deux racines ; aucun
second change n'est créé dans template.
Le référentiel unique des prompts est le projet prompts ; aucune copie de
prompt dans un projet consommateur n'est modifiée dans cette session.

## Décisions

Le bloc commun des onze prompts conserve les critères du rapport initial :
publication et sélection Valide évaluée, horodatages vérifiables et âge
strictement inférieur à 28 800 secondes. Au démarrage seulement, un rapport
absent, inexploitable, futur ou trop ancien entraîne l'évaluation existante.

La durée d'une session n'est pas la durée d'une tâche, d'un sous-job, d'un
change ou du contexte conversationnel. Le RUN parent conserve son choix et
ses preuves pendant sa session ; une reprise de cette session n'est pas
un nouveau démarrage initial. Une publication ultérieure ne remplace pas
spontanément ce choix. Aucun âge n'est remis à zéro artificiellement.

Une panne réelle conserve le traitement existant : suspension du mandat,
réévaluation immédiate, réconciliation puis qualification du repli. La
bascule automatique descend dans l'ordre de priorité du skill. Une
instruction explicite peut demander une réévaluation ; tout nouveau choix
doit être qualifié avant transmission métier. Un échec de test métier ou
un défaut CAB seul ne démontre pas une panne du modèle.

La source template ne contient pas encore de clause PLLM : ajouter une
section ciblée, sans recopier les autres ajouts propres à ses consommateurs.
Les copies consommatrices ne font pas autorité ; leur remplacement depuis
template relève d’une propagation distincte, sur précision explicite du développeur.
Aucune copie n'est modifiée et aucune synchronisation externe n'est exécutée ici.

## Validation et limites

Un premier lot contrôle les onze blocs identiques, les critères et les
empreintes des parties non concernées. Un second lot contrôle la cohérence
documentaire et la source template. La validation globale relit les deltas,
vérifie UTF-8/LF et les empreintes des fichiers hors périmètre, puis exécute
OpenSpec cible, standard global et strict global séparément.

Le contrôle porte sur le contrat documentaire. Il ne lance aucun modèle,
benchmark, RUN, prévol natif, service ou test CAB. Les changements textuels
sont réversibles en restaurant uniquement les clauses modifiées ; aucun
effet d'infrastructure ni migration n'est nécessaire.
