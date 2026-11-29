## MODIFIED Requirements

### Requirement: Dernier cycle dans le titre de chaque étape

Dans chaque onglet d’étape du détail de session, CAB MUST afficher le pictogramme du dernier passage immédiatement après le titre de l’étape. Sa taille MUST suivre celle du titre. À sa suite, « Dernier Cycle de cette étape » MUST présenter la durée et les quatre mesures de tokens de ce passage pour chaque rôle applicable, suivies d’une barre verticale et du coût total de ce passage en dollars.

#### Scenario: Dernier passage disponible

- **WHEN** l’étape possède plusieurs passages chronologiques
- **THEN** le pictogramme et les valeurs proviennent exclusivement du dernier passage observé de cette étape
- **AND** la durée est suivie de Token/Entrant, Token/Sortant, Tokens lus dans le cache et Tokens écrits dans le cache pour le ou les rôles applicables
- **AND** une barre verticale précède le coût total du passage, calculé sur les rôles applicables, avec le signe dollar après le montant
- **AND** une mesure indisponible affiche un tiret

#### Scenario: Aucun passage disponible

- **WHEN** l’étape n’a aucun passage observé
- **THEN** son titre reste seul sans résumé du dernier cycle

## ADDED Requirements

### Requirement: Dernier passage dans les blocs du Résumé

Dans le sous-onglet Résumé du cycle de la session, CAB MUST afficher les mesures du dernier passage de chaque étape observée à la suite du bouton de l’étape.

#### Scenario: Compteurs du dernier passage

- **WHEN** le dernier passage de l’étape est disponible
- **THEN** CAB affiche à la suite du bouton la durée sans libellé, une barre verticale, les compteurs Te, Ts, Tr et Tw séparés par des points médians, puis une barre verticale et le coût total du passage suivi du signe dollar
- **AND** CAB omet le libellé « Compteurs mesurés » et conserve les diagnostics de mesure en attente ou indéterminée
- **AND** le mode piloté identifie les compteurs par rôle et affiche un seul coût total pour le passage
- **AND** une mesure indisponible affiche un tiret
