## Purpose

Rendre CAB systématique pour les sept prompts de codage, avec profils direct et
piloté autonomes, rattachement réel, exceptions bornées et reprise protégée.

## ADDED Requirements

### Requirement: CAB obligatoire dans les sept processus de codage
SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP MUST utiliser le contrat CAB distribué
sur tout projet. SCM/CISM/ISM MUST rester directs ; SCMP/CISMP/ISMP/ACSP MUST
rester pilotés. Aucun autre protocole MUST être choisi à leur place. Les autres
processus MUST conserver leur contrat ; CAB MUST rester indépendant du compte,
du fournisseur et du modèle, sans copie de ses procédures dans les prompts.

#### Scenario: Projet proposant un protocole alternatif
- **WHEN** un de ces sept prompts est demandé dans un projet dont AGENTS propose un autre protocole
- **THEN** le processus applique CAB distribué, signale la divergence et ne modifie pas le cadrage local par déduction

#### Scenario: Compte root
- **WHEN** une session utilise le compte root ou un autre compte pris en charge
- **THEN** les identités et emplacements sont ceux du compte effectif, sans nom de compte codé en dur

### Requirement: Prévol et rattachement réels
Avant le codage, la session MUST vérifier le contrat actif, le profil et les
capacités CAB nécessaires, puis obtenir le rattachement de ses véritables
identités projet/session/RUN. Une identité ou capacité essentielle absente MUST
être signalée sans fabrication ni repli hors CAB. Le diagnostic autorisé MUST
rester possible ; un échec du seul agrégat statistique global MUST rester distinct.

#### Scenario: CAB absent
- **WHEN** le profil CAB nécessaire est absent ou incompatible
- **THEN** la session présente l’exception d’outillage et ne commence pas le codage hors CAB

#### Scenario: Notification push indisponible
- **WHEN** le rattachement et la boîte durable fonctionnent mais le canal push n’est pas qualifié
- **THEN** la session conserve les avis et les consulte selon CAB sans inventer une notification délivrée

### Requirement: Autonomie intégrale dans le mandat
Les choix nécessaires MUST être tranchés avant codage. Le codeur MUST réaliser,
tester, corriger et coordonner dans le mandat sans approbation intermédiaire.
Le parent MUST traiter seulement hors change, hors cadrage, outil absent,
consultation web et revue finale. Une session directe MUST conserver l’absence
d’orchestrateur ; aucune permission, ressource ou publication MUST être déduite.

#### Scenario: Test échoué dans le périmètre
- **WHEN** un essai du mandat échoue
- **THEN** le codeur le diagnostique et le corrige sans demander une validation par commande

#### Scenario: Préparation initiale
- **WHEN** une mission pilotée est confiée
- **THEN** les décisions requises, ressources et critères sont cadrés avant exécution, puis le parent attend les exceptions ou le dossier final

### Requirement: Reprise et clôture du seul RUN
La reprise MUST conserver identités, reçus, avis et effets protégés. Les RUN
historiques MUST suivre une adoption explicite à frontière sûre, jamais une
migration implicite. La clôture MUST appliquer le profil CAB courant au seul
RUN, après preuves et rapport, sans modifier les autorisations Git du prompt
ni propager les changements vers des consommateurs sans mandat distinct.

#### Scenario: RUN historique encore actif
- **WHEN** le corpus est mis à jour pendant qu’un RUN historique travaille
- **THEN** la livraison ne modifie ni ses permissions ni ses identités et sa migration reste une opération distincte
