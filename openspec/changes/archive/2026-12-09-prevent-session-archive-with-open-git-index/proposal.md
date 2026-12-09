# Bloquer l’archivage d’une session dont l’index Git est ouvert

## Motif

Un RUN peut porter une preuve de clôture alors que l’index Git de son change et de sa session reste ouvert. Autoriser son archivage masque le travail Git encore associé à cette session.

## Évolution

Évaluer l’index exact du RUN au moment de proposer l’archivage. Lors de la confirmation, revérifier l’état sous verrou avant toute création d’archive. Afficher l’identifiant et l’état de l’index ouvert, en conservant les preuves et les reçus existants.

## Périmètre

La règle s’applique à tous les projets. La capture CICDF et GITF conserve ses règles. Le RUN Incidents et son index sont réservés au futur travail de factorisation.
