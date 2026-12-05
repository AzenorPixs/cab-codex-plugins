# Reprise complète d’un change pour refactorisation

Version : 0.0.1

## Initialisation et autorisation

Résoudre `RCF` avec l’identifiant exact d’un change du projet.
La commande de résolution est `cab prompt RCF --change <id> --project-root <racine>`.
Vérifier la révision active, la racine, les cadrages, les spécifications
canoniques, le protocole et le mandat CAB actifs. Vérifier que le change est
archivé ou ouvert et partiellement réalisé. Relever, en lecture seule,
le comportement existant à préserver, les preuves et les dépendances.
Les anomalies observées servent au cadrage.

Ouvrir un nouveau RUN de 12 étapes avec `action_prompts=["RCF"]`
et le mandat NV. GIT peut l’accompagner sur autorisation explicite.
Inscrire au cadrage les chemins OpenSpec source et destination,
ou leur dossier parent commun, et les ressources utiles à la réalisation.
Préparer la qualification et les critères de réussite selon CAB et
annoncer chaque étape. CICD, CICDF et CABU relèvent de la livraison d’une
évolution distincte de CAB. Respecter les préconditions de TED si le
développeur l’invoque pour qualifier le déploiement.

## Prévol de remise à zéro, dans l’étape 1

Appeler `change_refactoring` avec l’action `preview`. Classer les fichiers
du change en preuves de réalisation ou documents de cadrage encore utiles.
Les documents de cadrage reconnus sont protégés. Déclarer explicitement
avec `keep` les autres documents nécessaires qui ne constituent pas des
preuves. Présenter le déplacement prévu, les tâches à remettre à zéro,
les chemins à retirer, leurs raisons et l’effet SGS. Obtenir l’autorisation
explicite du développeur pour ce prévol et son empreinte.

Appeler `apply` avec le même périmètre, l’empreinte, la décision du
développeur et un identifiant de requête stable. Attendre `COMPLETED`.
Consulter le même reçu avec `status` après un résultat perdu. Un état
`RESET` permet de reprendre uniquement le recalcul avec `resume`.
Un état `UNKNOWN` impose une réconciliation CAB avant tout nouvel effet.
Les archives hébergeant des contributions SGS d’autres changes sont
protégées tant que leur reprise n’a pas été résolue.

Vérifier qu’il existe un seul change ouvert sous l’identifiant demandé,
que toutes ses tâches sont décochées et que ses preuves de réalisation
et son ancien `STATISTICS.md` ont disparu. Vérifier l’empreinte du
rapport global recalculé. Les reçus précédents restent disponibles
pour l’audit et ne servent pas à qualifier la reprise.

## Réalisation, contrôles et clôture

Repartir du code actuel avec les douze étapes du protocole CAB. Aux
étapes Analyse, Cadrage et Spécification, définir les comportements à
préserver et les objectifs vérifiables. Utiliser les exigences existantes
pour la référence fonctionnelle et chaque tâche pour la validation.
Consigner la version conservée à l’étape 5 avec NV. Implémenter et
qualifier le refactoring, les régressions et les gains mesurables.
Cocher les tâches uniquement sur des preuves nouvelles du RUN.

Tous les essais s’exécutent dans l’atelier CAB sous `/tmp`. À l’étape 9,
réarchiver le change une fois les tâches vérifiées. Vérifier les deltas
déjà intégrés avant toute synchronisation du canon. Préserver les
spécifications canoniques auxquelles le refactoring se conforme.
À l’étape 10, vérifier le Nettoyage obligatoire et la restitution des
ressources. À l’étape 11, appliquer GIT sous NV si un envoi est autorisé,
ou suivre le parcours CAB sans livraison.

À l’étape 12, vérifier le reçu de clôture et le nouveau `STATISTICS.md`
généré par SGS sur le RUN de reprise seul, ainsi que sa contribution au
global. Vérifier la version, les tags, l’archive et le comportement du
projet pour le périmètre repris.
