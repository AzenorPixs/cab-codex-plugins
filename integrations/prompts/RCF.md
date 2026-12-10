# Reprise complète d’un change pour refactorisation

Version : 0.0.4

## Development Map et registre des codes de lot

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

## Initialisation et validation du plan

Résoudre `RCF` avec l’identifiant exact donné et la racine du projet.
Utiliser `cab prompt RCF --change <id> --project-root <racine>` et vérifier
la révision active, le protocole et le mandat CAB. Examiner en lecture
seule la cible, les archives et changes actifs pertinents, les preuves,
le canon et les dépendances. Confirmer que la reprise complète est
justifiée et préciser les comportements à préserver.

Présenter au développeur le plan, les critères à requalifier, les fichiers
et la cible exacte du RUN, puis obtenir sa validation explicite. Pour une
cible archivée, conserver l’archive en place et réutiliser un seul
successeur cohérent s’il existe. Sinon proposer un change successeur
ciblé, rattaché à l’identifiant, au chemin et aux preuves de l’archive.
Pour une cible ouverte et partiellement réalisée, reprendre la même cible.
Justifier la décision à partir de l’inventaire des changes et du canon.

## Requalification avec conservation de l’historique

Préserver les cases, rapports statistiques, preuves, critères et repères
historiques. Documenter les seules tâches nouvelles de requalification
avec leur rattachement aux tâches historiques, les critères courants
et les preuves attendues. Un critère modifié exige une preuve actuelle.
Les preuves nouvelles sont liées au RUN de reprise et distinguées des
preuves historiques. Appliquer ACL à la carte, au registre et aux sous-lots
concernés.

Ouvrir le RUN de douze étapes de la cible approuvée par le parcours direct
SCM avec les mandats `CAB` et `NV`. Déclarer `action_prompts=["SCM"]`
pour ce RUN et conserver
la révision et le SHA-256 de RCF dans les décisions du cadrage, avec la
cible d’origine et la filiation. L’action automatique de remise à zéro
n’est pas utilisée. Annoncer chaque étape.
GIT relève d’une autorisation explicite. Les validations utilisent
l’atelier CAB sous `/tmp` et respectent les préconditions de TED lorsque
ce mandat est invoqué. Conserver les spécifications canoniques auxquelles
le refactoring se conforme. Ne cocher une nouvelle tâche que sur preuve.

## Archivage, nettoyage et clôture

Vérifier les tâches et les nouvelles preuves avant d’archiver
uniquement le change réalisé dans ce RUN. Vérifier les liens historiques,
le Nettoyage et le parcours de publication éventuellement autorisé.
À la clôture, contrôler le reçu CAB et le rapport SGS de la reprise.
Pour une cible ouverte reprise dans le même change, CAB produit la
contribution du nouveau RUN avec ses bornes et conserve la provenance des
contributions antérieures. Pour un successeur, le rapport de l’archive
source reste en place et distinct du rapport du successeur.
