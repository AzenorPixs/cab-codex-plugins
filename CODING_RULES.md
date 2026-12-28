# CODING_RULES.md — Règles générales par langage

Version : 0.1

Ce référentiel commun contient les règles générales par langage.
Les règles communes, autorisations et priorités restent définies dans
[AGENTS.md](AGENTS.md). Consulter uniquement les sections des langages
concernés avant modification, puis appliquer les conventions propres
au projet de `TECHNICAL.md` et les outils et configurations de `DEVOPS.md`.
Ces documents ne dispensent d'aucune validation requise.

## Python

Respecter la plage Python de `pyproject.toml` et les versions effectivement
supportées ; utiliser l'interpréteur et l'environnement retenus par le projet.
Privilégier la bibliothèque standard si elle répond simplement au besoin.

Le code DOIT capturer des exceptions précises lorsque nécessaire, préserver
leur cause en cas de transformation, éviter les captures générales masquant
les erreurs, employer les gestionnaires de contexte adaptés et éviter
les arguments par défaut mutables et effets de bord inutiles à l'import.

Privilégier les annotations de types pour les nouveaux contrats publics
et interfaces dont elles améliorent la compréhension.

Pour chaque fichier modifié : `python3 -m py_compile "<fichier.py>"`.
Exécuter les tests applicables avec le mécanisme du projet et les contrôles
de style, analyse statique et types configurés pour le périmètre.

Pour Django, respecter les conventions du projet sur les modèles,
migrations, transactions, contrôles et tests.

## JavaScript et TypeScript

Respecter Node.js, navigateurs et outils de construction supportés,
le système de modules, les conventions et contrats API existants.
Toute conversion JavaScript ↔ TypeScript nécessite une demande ou validation
concernant cette conversion.

Le code DOIT traiter explicitement les rejets et promesses abandonnées,
libérer les abonnements, écouteurs et temporisateurs nécessaires et valider
les données externes à l'exécution. Les types TypeScript ne remplacent
pas cette validation ; `any` et suppressions de diagnostic DOIVENT être
limités et justifiés.

Avant validation, exécuter les tests et constructions applicables avec
les commandes et configurations du projet, ainsi que lint et contrôles
de types configurés. Les tests unitaires frontend requis DOIVENT s'exécuter
dans les navigateurs de `DEVOPS.md`, en mode headless.

Toute modification d'interface nécessite les vérifications navigateur
applicables : la construction seule ne valide ni visuel ni interactions.

## HTML, CSS et autres langages

HTML/CSS DOIVENT respecter navigateurs cibles, conventions de composants,
thèmes, accessibilité et comportement responsive du projet, avec construction
et contrôles navigateur applicables.

Pour tout autre langage, l'agent DOIT identifier versions supportées,
conventions, outils de vérification configurés et tests applicables,
appliquer les règles communes et signaler tout mécanisme de validation absent.
