## ADDED Requirements

### Requirement: Reprise de RUN assistée par le protocole CAB

CAB MUST exposer l’inspection, l’aperçu, l’application et le suivi d’une reprise du RUN courant. L’aperçu MUST lier l’action, l’état vérifié, les preuves et l’autorité applicable. CAB MUST revérifier ces éléments avant effet et conserver les intentions et reçus initiaux.

#### Scenario: Action déjà autorisée par le mandat
- **WHEN** la reprise reste dans le mandat et toutes les préconditions de l’aperçu sont satisfaites
- **THEN** CAB permet au codeur de l’appliquer sur le même RUN sans validation intermédiaire supplémentaire

#### Scenario: Décision réservée au développeur
- **WHEN** l’action étend le mandat ou exige un arbitrage sur les sources, la cible ou la version
- **THEN** CAB expose les effets exacts et exige la décision liée à l’aperçu courant avant toute mutation

#### Scenario: Réponse perdue ou observation devenue obsolète
- **WHEN** l’appel est répété avec le même identifiant et les mêmes entrées, ou l’état diverge depuis l’aperçu
- **THEN** CAB restitue le même reçu pour la répétition et refuse l’effet si l’aperçu est obsolète ou si les entrées diffèrent sous le même identifiant

### Requirement: Reprise d’une opération dont le lancement est exclu

CAB MUST constater un refus terminal de prévol lorsqu’une opération encore en file est devenue inadmissible et que l’absence de lancement est prouvée. Le reçu MUST préserver la demande et les preuves. Une tentative ultérieure MUST utiliser un reçu distinct et un passage autorisé. Un effet lancé dont l’issue demeure incertaine MUST rester protégé.

#### Scenario: Réservation expirée avant lancement
- **WHEN** une opération attend en file, que sa réservation a expiré et que CAB établit l’absence de lancement
- **THEN** CAB enregistre l’échec du prévol et permet au RUN de poursuivre sans succès de contrôle fabriqué

#### Scenario: Effet indéterminé
- **WHEN** CAB ne peut pas exclure le lancement ou établir son résultat
- **THEN** il expose la vérification requise, conserve l’intention et bloque toute répétition de l’effet

### Requirement: Publication d’un RUN direct parallèle du même chat

CAB MUST appliquer au worker de publication la même règle de rattachement que pour les opérations Git de session. Le worker MUST revérifier l’identité native et rattacher chaque intention et reçu au RUN exact.

#### Scenario: Deux RUNs directs rattachés au même chat
- **WHEN** la liaison native vérifiée autorise le RUN direct parallèle ciblé
- **THEN** le worker traite sa seule publication avec les réservations et preuves de ce RUN

#### Scenario: Autre identité ou autre périmètre
- **WHEN** le connecteur ne possède pas une liaison native admissible pour le RUN ciblé
- **THEN** CAB indique le motif et refuse le lancement de la publication

### Requirement: Réconciliation d’un bail expiré après une publication confirmée

CAB MUST permettre de terminer le passage lorsque la publication du même RUN est confirmée et que les preuves du commit, des références et des écritures couvertes concordent. La réconciliation MUST conserver l’expiration, les reçus de publication et les empreintes, puis libérer les seules protections prouvées.

#### Scenario: Journal publié avant validation du passage
- **WHEN** le bail du journal a expiré et que le reçu, le commit et l’empreinte du contenu publié concordent
- **THEN** CAB constate l’écriture déjà publiée et autorise la validation du passage sans créer un autre commit ou répéter l’envoi

#### Scenario: Preuve de publication contradictoire
- **WHEN** le contenu publié ou les références divergent de la preuve attendue
- **THEN** CAB conserve les reçus et expose l’écart avant toute restitution fondée sur ces preuves

## MODIFIED Requirements

### Requirement: Index Git isolé par session

CAB MUST lier chaque connexion MCP à son RUN natif vérifié et refuser les opérations Git pour un autre RUN. CAB MUST réserver les fichiers avant modification, refuser les réservations concurrentes d’un même fichier physique, gérer un index isolé par session et refuser l’indexation lorsque l’attribution ou l’état est incertain.

#### Scenario: Réservation et restitution par profil

- **WHEN** une session écrit un fichier
- **THEN** le profil par tentative exige sa réservation à l’ouverture du passage qui l’écrit
- **AND** le profil historique conserve la restitution dès la fin de l’écriture

#### Scenario: Restitution d’une écriture avant qualification

- **WHEN** une écriture est terminée et le bail est restitué à la frontière de tentative ou selon le profil historique
- **THEN** CAB conserve son empreinte et exige pour l’indexation ultérieure la qualification de la révision, des octets identiques à la preuve et l’absence de réservation étrangère

#### Scenario: Tests et lectures des sources

- **WHEN** un agent lit des fichiers du projet, y compris lors d’un test local
- **THEN** il ne réserve aucun fichier pour ces lectures et lit l’arbre qualifié du RUN en lecture seule dans le sandbox, y compris le worktree du change si le profil en prévoit un
- **AND** les nouveaux fichiers de test restent sous /tmp ou dans le banc Debian 13 Docker ou LXC qualifié
- **AND** les fichiers de test restent exclus des réservations et de l’indexation CAB

#### Scenario: Échéance du verrou d’écriture

- **WHEN** un verrou d’écriture reste actif
- **THEN** CAB avertit le propriétaire une minute avant l’échéance de cinq minutes
- **AND** les restitutions suivent les règles d’avis du registre des réservations

#### Scenario: Deux sessions et fichier partagé

- **WHEN** deux sessions préparent des fichiers distincts ou revendiquent un même fichier
- **THEN** leurs index restent distincts et CAB refuse une attribution concurrente ambiguë dans une arborescence partagée
- **AND** les éditeurs extérieurs conservent les droits accordés par le système

#### Scenario: Archivage du change

- **WHEN** le change est archivé avant la fin de sa livraison
- **THEN** CAB conserve les index nécessaires et leurs preuves jusqu’au résultat confirmé

#### Scenario: Préservation des objets de session

- **WHEN** une étape validée est indexée
- **THEN** CAB protège l’arbre Git et son commit de base par des références internes non publiées jusqu’à la livraison confirmée et au retrait contrôlé de l’index

### Requirement: Reprise bornée du commit non émis
CAB MUST inspecter et reprendre, sous l’autorité du profil de reprise applicable, le même reçu PARTIAL dont le commit a échoué avant les références. Le CAS MUST lier RUN/SID/génération/acteur, état autorisé, projet, source, politique, HEAD/index/réservations et version. L’échec et son reçu MUST rester conservés ; seule une nouvelle tentative corrélée du commit MAY être admise. Version et projection MUST NOT être rejouées.

#### Scenario: Même livraison après conflit de version
- **WHEN** le commit est FAILED avant références et toutes les étapes aval restent non émises
- **THEN** CAB admet une nouvelle tentative corrélée après inspection et CAS exacts sans recréer une livraison. Une extension de portée ou une résolution de conflit conserve son régime d’autorisation propre

#### Scenario: État fermé, incertain ou protégé
- **WHEN** le RUN est CLOSED, BLOCKED ou FINALIZING, ou un effet est UNKNOWN, un bail ou une opération reste actif
- **THEN** CAB refuse la reprise et conserve tous les reçus et protections

#### Scenario: Réponse perdue ou appels concurrents
- **WHEN** la même demande est répétée après perte de réponse ou présentée simultanément
- **THEN** CAB retourne le même reçu sans déclencher une seconde tentative et refuse toute entrée différente sous le même identifiant

#### Scenario: Nouveau passage après commit récupéré
- **WHEN** la reprise réussit le commit d’une livraison suivie par un passage Publication déjà fermé
- **THEN** CAB crée un passage de reprise distinct et y rattache le commit récupéré avant toute opération aval
- **AND** la livraison, le passage en échec et les reçus antérieurs conservent leur identité.

### Requirement: Construction et publication natives des artefacts de livraison
CAB MUST construire et publier les artefacts activés dans les parcours CICD et CICDF à l’aide de ses fonctions natives. Il MUST conserver un reçu par format et par forge, et protéger les résultats indéterminés contre le rejeu.

#### Scenario: Construction des formats activés
- **WHEN** le projet active des artefacts Debian ou Docker
- **THEN** CAB construit ces artefacts avec la recette locale et actualise leur inventaire
- **AND THEN** une image Docker reçoit les tags `<ID>:latest` et `<ID>:<VERSION>`

#### Scenario: Publication de la version livrée
- **WHEN** les envois Git et les constructions sont confirmés
- **THEN** CAB appelle la fonction de chaque forge présente dans la livraison pour les seuls formats construits et la version livrée
- **AND THEN** le moteur conserve les réponses incertaines et relit les artefacts confirmés

#### Scenario: Report explicite de publication
- **WHEN** le développeur diffère les publications d’un RUN et d’une version
- **THEN** CAB conserve la décision sur ce seul reçu, avec les étapes de publication comme non exécutées

#### Scenario: Construction CICD à partir de la révision retenue
- **WHEN** un change CICD sur worktree possède un commit qualifié pour la publication
- **THEN** CAB construit les artefacts depuis cet arbre immuable, atteste son identifiant sur le reçu de construction et protège les autres arborescences de travail
