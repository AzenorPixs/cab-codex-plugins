## ADDED Requirements

### Requirement: Lisibilité des registres d’incidents

Les registres global et par projet MUST afficher une coche verte accessible comme « Résolu » pour `RESOLVED` et les autres états en texte. Les colonnes hors Résumé MUST se limiter à la largeur nécessaire pour afficher chaque champ entier sur une ligne. Le Résumé MUST occuper l’espace restant, sur trois lignes au maximum avec une ellipse en cas de débordement. Si les colonnes ne tiennent plus, CAB MUST afficher une présentation compacte sans défilement horizontal.

#### Scenario: Lecture des états et du résumé dans les deux registres

- **WHEN** le registre global ou celui d’un projet affiche un incident résolu avec un long résumé
- **THEN** la colonne État montre une coche verte accessible comme « Résolu »
- **AND** en présentation tabulaire le résumé s’ajuste à l’espace laissé par les autres colonnes, avec une ellipse après trois lignes au maximum
- **AND** le résumé complet reste consultable dans l’overview

#### Scenario: Lecture lorsque les colonnes ordinaires dépassent la largeur disponible

- **WHEN** les colonnes ordinaires du registre dépassent la largeur disponible
- **THEN** l’interface utilise la présentation compacte et les champs restent consultables sans défilement horizontal

### Requirement: Liens de l’overview d’un incident

L’overview MUST conserver le résumé complet et afficher le nom du projet comme lien vers sa fiche. Si une session de codage est associée au RUN de l’incident, l’overview MUST fournir un lien vers sa vue.

#### Scenario: Navigation depuis une déclaration

- **WHEN** l’utilisateur ouvre l’overview de l’incident
- **THEN** le nom du projet ouvre sa fiche
- **AND** si le RUN est associé à une session de codage, le lien de session ouvre sa vue
- **AND** en l’absence de session associée, seul le lien vers le projet est proposé
