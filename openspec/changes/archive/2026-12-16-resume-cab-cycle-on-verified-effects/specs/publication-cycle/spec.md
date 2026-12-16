## ADDED Requirements

### Requirement: Réutilisation des résultats par entrées qualifiées

Un contrôle local MAY déclarer ses entrées dans le périmètre du RUN. CAB MUST vérifier ces entrées avant d’enregistrer la preuve et lorsque la preuve est réutilisée. Une recette inchangée dont les entrées concordent MUST rester utilisable après une édition documentaire ou une relocalisation autorisée. Un changement de commande, d’entrée ou de preuve MUST rendre nécessaire une nouvelle qualification.

#### Scenario: Édition sans incidence sur un contrôle
- **WHEN** les sources du RUN évoluent en dehors des entrées déclarées d’un contrôle réussi
- **THEN** CAB conserve le reçu existant sans réexécuter le contrôle

### Requirement: Brouillon de journal attribué à sa tentative

Lors d’une reprise ou d’une avance de branche, CAB MUST pouvoir identifier le brouillon attribué au change et comparer l’historique restant à sa base attestée. CAB MUST préserver l’historique et attendre une seule entrée du change. Une divergence historique MUST rester visible.

#### Scenario: Journal de la base enrichi
- **WHEN** le journal local ne diffère de la base attestée que par un brouillon du même RUN
- **THEN** CAB traite ce brouillon comme l’entrée à valider et non comme une entrée historique
