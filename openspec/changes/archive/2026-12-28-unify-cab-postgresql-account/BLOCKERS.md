# Dépendances non satisfaites

RUN : CAB-SINGLE-POSTGRESQL-ACCOUNT-20261228

- CAB 4.28.11 traite tout RUN qui porte GIT comme Git seul, avec scope=change, et refuse le build Debian demandé par CICDF. Aucun effet de publication engagé. Reprendre le change existant en SCM avec CICDF, qui inclut la publication des références Git.
