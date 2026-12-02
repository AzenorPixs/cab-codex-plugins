## Réalisation

- [x] 1. Accepter le seul rapport de clôture attesté, qu’il soit suivi ou non dans Git.
- [x] 2. Vérifier les refus d’un rapport divergent et d’un autre fichier modifié.
- [x] 3. Valider le canon, le change et la réconciliation en lecture seule sur le cas Export.

## Preuves

- Onze scénarios PostgreSQL réussis, avec un dépôt jetable où le rapport
  de clôture est ajouté puis committé. Le rapport divergent et une
  modification de la proposition sont refusés.
- Canon et change OpenSpec validés strictement.
- Prévol Export réel réussi en lecture seule sur le commit Nautilus
  `df5b6d898f60a7ffa00857a09ba2d8bda48f9142`. Le reçu de retrait reste protégé
  jusqu’à l’activation du correctif.
