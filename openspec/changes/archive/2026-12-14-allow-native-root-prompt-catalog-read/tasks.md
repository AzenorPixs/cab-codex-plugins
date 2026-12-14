# Tâches

## 1. Contrat et réalisation

- [x] 1.1 Aligner la résolution des prompts sur la consultation native sans grant et documenter le comportement.
- [x] 1.2 Préserver la résolution habituelle des profils déjà autorisés, les règles du catalogue et les contrôles des opérations à effet.

## 2. Qualification

- [x] 2.1 Vérifier les prompts directs et pilotés, LIST, un alias, une variante numérotée, les arguments et le rejet d’une révision inactive.
- [x] 2.2 Vérifier les refus d’identité, de contexte et d’état, les refus d’ouverture de RUN et d’ajout de mandat, et l’absence d’effet de la lecture sur les autorisations.
- [x] 2.3 Vérifier OpenSpec et la cohérence documentaire.

## Sous-lots

- `allow-native-root-prompt-catalog-read-SL01`, code non attribué. Contrat et réalisation, tâches 1.1 à 1.2.
- `allow-native-root-prompt-catalog-read-SL02`, code non attribué. Qualification, tâches 2.1 à 2.3. Dépend du premier sous-lot.

La reproduction historique et le rejeu dans un chat Codex ouvert à la racine de popenidm sont suivis par le RUN. Le rejeu après installation dépend du reçu CABU.

Reçus CAB du RUN SCM-NATIVE-PROMPT-READ-20261214-01 : change OpenSpec strict 2510, témoin 4.16.2 reproduisant les refus CGP, SCMP et LIST 2512, quatre tests de recette réussis 2513, canon OpenSpec strict 2514 et compilation 2515.
