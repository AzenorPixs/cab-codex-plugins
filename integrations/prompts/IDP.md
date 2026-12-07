# Intention du projet

Version : 0.1.1

## Mode direct et entrée

Exécuter la procédure dans la conversation courante. Identifie la racine réelle
et lis les règles du projet puis les sources non sensibles nécessaires.
Consulte le parcours CAB et `project_state_observe`. L’intention suppose un
besoin ou une opportunité identifiés et un cadrage qui reste à établir. Si
l’état déclaré ou les faits établissent un autre jalon, restitue l’écart et
oriente vers `DOP` sans écrire.

## Établir la fiche

Réutilise les informations déjà données. Pose uniquement les questions
indispensables parmi les inconnues suivantes et distingue faits, hypothèses
et décisions. Propose un `PROJECT.md` sommaire en français avec quatre rubriques :

- **Besoin ou opportunité**. Problème observé et motivation.
- **Personnes concernées**. Utilisateurs, bénéficiaires et situations.
- **Résultat attendu**. Changement recherché et premier signe observable.
- **Questions ouvertes**. Hypothèses et décisions à traiter au cadrage.

## Validation et écriture

Présente le texte exact à valider avant toute écriture. Si `PROJECT.md`
existe, cite le passage à compléter et préserve le reste. Si la source change
après cette validation, propose le nouveau delta avant de l’appliquer. Quand
le développeur valide le texte, écris le seul delta prévu et relis le fichier.
Si les informations ou la validation manquent, restitue la fiche proposée et
les éléments à confirmer, puis arrête cette invocation.

Cette procédure ne démarre ni RUN piloté, ni OpenCode. Aucun autre fichier,
spécification, change, état du projet, commit ou effet externe n’est modifié.
La fiche validée documente `intention`. Réévalue le jalon avec CAB après
relecture, même avec une valeur déjà déclarée, et restitue la concordance.
Propose `EDP` si le développeur veut ouvrir effectivement le cadrage. Toute
écriture d’état suit séparément le mandat applicable du protocole CAB.
