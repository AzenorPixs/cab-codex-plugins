# Cadrage du codeur par ACSP

## Résolution et transmission

Dans CISMP et ISMP, l'orchestrateur résout le dossier des prompts et l'index
depuis DEVOPS.md du projet réel. Il identifie ACSP dans cet index, lit le
fichier courant intégralement et relève chemin résolu, version déclarée,
SHA-256 et longueur du contenu source. Aucun chemin de repli `PROMPTS/ACSP.md`
ni copie embarquée n'est imposé. Une régénération de DEVOPS.md entraîne la
relecture des informations utiles à cette résolution.

Après les préconditions du protocole applicables au cadrage, l'orchestrateur
transmet le contenu intégral par le mécanisme autorisé à la session codeur
exacte. Ni résumé, ni lien, ni seul chemin ne remplacent ce contenu. Si le
transport impose plusieurs parties, leur ordre et leur complétude sont
vérifiables avant lecture et validation de l'ensemble ; aucune troncature
silencieuse n'est acceptable. Le protocole conserve ses mécanismes de transport,
de réservation et de preuve : aucun nom d'API ou de commande n'est ajouté ici.

## Barrière avant travail métier

Le cadrage ou sa lecture d'amorçage ne constitue pas un mandat d'implémentation
et n'autorise aucun accès métier supplémentaire. L'orchestrateur conserve
les traces natives accessibles de transmission complète et de lecture,
corrélées au projet, change, RUN et session lorsqu'ils existent, avec chemin,
version, empreinte et longueur source. Il vérifie la concordance et obtient
l'accusé du codeur identifiant ce cadrage et les obligations applicables.
L'accusé seul, une empreinte recopiée ou une affirmation textuelle ne démontrent
pas le chargement. L'empreinte identifie la source ; elle ne prouve pas la
compréhension du texte. Sans preuve vérifiable du chargement intégral, le
premier mandat métier attend ; les autres travaux indépendants autorisés
peuvent continuer sans faux reçu ou contournement.

## Continuité et application

Chaque nouvelle session native de codeur reçoit son propre cadrage vérifié,
même si le RUN ou le change restent identiques. À la reprise ou après
compactage, vérifier la session, la source et la disponibilité des règles
dans le contexte ; recharger en cas de doute, perte de contexte ou changement
de version/contenu. Une preuve toujours valable pour la même session et la
même source reste réutilisable après vérification, sans envoi répétitif inutile.

L'orchestrateur référence le cadrage actif dans les mandats et vérifie son
application dans les comptes rendus. Un écart suspend les opérations concernées
jusqu'à correction et revalidation dans les permissions applicables ; aucun
effet incertain n'est rejoué. ACSP complète AGENTS.md et les contrats du
pilotage sans changer leur priorité ou étendre le mandat.

## Fichiers et vérifications

Le même bloc métier est placé avant les étapes d'exécution dans CISMP et
ISMP ; leurs versions seules sont incrémentées. ACSP reste compatible et
inchangé. L'index et les descriptions concernées renvoient à ce contrat ;
les mécanismes techniques restent dans PROTOCOLE_PILOTAGE.

Les contrôles documentaires couvrent résolution, source absente, transmission
complète ou tronquée, accusé insuffisant, nouvelle session, reprise,
changement de source et écart de comportement. Ils vérifient parité des deux
prompts, ordre avant mandat métier, références, versions, UTF-8/LF et OpenSpec
strict. Ils ne prouvent pas une exécution réelle de session pilotée.
Aucune migration ni dépendance ajoutée ; retour par correctif documentaire
autorisé, avec préservation des preuves et des sessions déjà engagées.
