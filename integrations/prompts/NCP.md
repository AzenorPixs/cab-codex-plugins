# Nettoyage contrôlé du projet

Version : 0.0.2

## Development Map et registre des codes de lot

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

## Objet

Établir la légitimité des fichiers et dossiers présents dans le projet à
partir des preuves disponibles. Soumettre au développeur les chemins dont
la suppression est justifiée, y compris les sources réellement obsolètes et
les résidus de tests, constructions, exports ou rapports étrangers au projet.

NCP applique ce contrat en mode direct. NCPP reprend le même contrat en
mode piloté. Charger le noyau du protocole CAB distribué et le mandat CAB
pour l’identité, les restrictions, les réservations et les preuves.
L’invocation autorise l’inventaire en lecture seule et la présentation
du bilan dans la conversation.

## 1. Racine et sources d’autorité

Vérifier la racine canonique, le projet demandé et les règles locales
applicables. Lire, selon l’ordre prescrit, les cadrages, les règles de
langage, la cartographie et les spécifications OpenSpec nécessaires.
Examiner le code, la configuration, les tests, les déclarations de build
et de paquet, les points d’entrée et les références documentaires
associées aux chemins évalués. Présenter les contradictions entre sources
avec leurs références avant de conclure.

Le périmètre couvre les fichiers présents à l’intérieur de la racine
autorisée. Les liens symboliques sont inventoriés comme des entrées et les
montages comme des frontières. L’examen ne suit pas une cible hors racine
et ne s’étend pas à un autre projet. Les exclusions de lecture et les
protections du projet restent applicables.

Un retrait d’archive OpenSpec relève du parcours dédié de SCM ou FCM.
Une modification du référentiel OpenSpec relève du prompt spécificatif.
Restituer le candidat et les preuves au développeur pour cette orientation.

## 2. Inventaire en lecture seule

Établir l’inventaire par portions vérifiables de l’arborescence. Inclure
les chemins suivis, non suivis, ignorés et cachés, sous réserve des règles
applicables. Pour un sous-arbre protégé, exclu ou inaccessible, relever
uniquement les métadonnées autorisées et noter la limite de couverture.
Ne pas ouvrir les secrets, bases navigateur, journaux sensibles ni leurs
copies. Pour une dépendance générée ou une famille homogène, une preuve
commune peut couvrir ses descendants si leur périmètre est déterminé.

Pour chaque chemin ou famille couverte, déterminer son rôle et son usage.
Vérifier les références directes et indirectes pertinentes, les imports
dynamiques, l’autodécouverte, les conventions de noms, la construction,
les migrations, le packaging, les tests et l’exploitation. Préciser les
recherches réalisées et les usages qui n’ont pas pu être vérifiés.

Attribuer un des états suivants selon les preuves.

- **Légitime.** Une exigence, une convention applicable ou un
  consommateur établi justifie sa présence, y compris pour un test,
  une preuve durable ou un artefact régénérable autorisé.
- **Source obsolète.** Une suppression de capacité, un remplacement
  ou un arrêt de prise en charge est attesté et les usages pertinents
  ont été vérifiés. Citer la preuve du retrait ou du remplacement.
- **Étranger au projet.** La provenance ou la fonction est établie
  et aucun usage pour les sources, la validation, la livraison ou la
  traçabilité du projet n’a été trouvé dans le périmètre contrôlé.
- **Indéterminé ou protégé.** Un doute, une frontière d’accès, une
  réservation ou une règle de conservation empêche de conclure.
  Indiquer le contrôle qui permettrait de lever ce doute.

Un nom, l’ancienneté, l’état Git, une règle d’exclusion ou une absence de
référence textuelle n’établissent pas à eux seuls l’obsolescence.
Si un dossier contient des entrées d’états différents, examiner les
candidats séparément et préserver les autres descendants.

## 3. Propositions et approbation

Présenter la racine et les zones couvertes, puis proposer des lots
indépendants de suppressions. Pour chaque lot, préciser les éléments suivants.

- Les chemins relatifs exacts, leur type et leur état Git lorsque autorisé.
- Le motif et les preuves, avec les consommateurs et dépendances examinés.
- Les conséquences attendues, les vérifications et le moyen de retour arrière.
- Pour un dossier, la liste complète de ses descendants à retirer, ou un
  manifeste déterministe joint à la proposition qui permet de les vérifier.

Les éléments indéterminés figurent à part dans le bilan. Si aucun candidat
n’est prouvé, conclure sur l’inventaire et ses limites.

**Toute suppression attend une validation explicite du développeur** qui
identifie le lot et l’effet demandé. Une suppression locale et un retrait
de l’index Git sont des effets distincts. L’approbation d’un lot ne vaut ni
accord pour un autre lot, ni autorisation de commit, de publication ou de
réécriture d’historique.

## 4. Exécution après décision

Relire la racine, les chemins, leur identité, leur état et les
consommateurs avant tout effet. Vérifier les réservations CAB et l’absence
de travail concurrent sur le lot. Une modification depuis la proposition,
un manifeste incomplet ou la découverte d’un nouveau consommateur impose
un nouveau constat et une validation actualisée du lot.

Appliquer uniquement les chemins validés par un parcours CAB autorisé.
Préserver les autres écritures et les preuves historiques. Pour un effet
non pris en charge par le protocole actif, restituer précisément le
blocage. Les essais nécessaires après suppression passent par l’atelier
du RUN sous /tmp, puis par l’étape 10 Nettoyage. Indiquer les suppressions
effectives, les contrôles exécutés et les éléments encore en attente.
