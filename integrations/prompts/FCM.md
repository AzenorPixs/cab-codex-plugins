# Factorisation contrôlée des changes OpenSpec archivés

Version : 0.0.7

## Development Map et registre des codes de lot

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

## 1. Inventaire en lecture seule

Résoudre les références dans le catalogue actif. Vérifier la racine du
projet et appliquer son cadrage, le protocole et le mandat CAB actifs.
Inventorier intégralement la configuration et les spécifications
canoniques OpenSpec, les changes ouverts et les archives. Examiner les
deltas, tâches, rapports SGS et autres pièces de provenance, notamment les
revues, décisions, reçus et rapports de blocage. Relever les liens entrants
vers chaque archive et ses fichiers dans les cadrages, la cartographie, les
spécifications et les autres documents concernés. Vérifier les usages dans
le code lorsque nécessaire. Signaler les lectures impossibles et respecter
les exclusions du projet.

Relever les codes propres, leurs preuves, les repères provisoires,
les anciens sous-lots et leurs alias et rattachements, ainsi que l’état
des supports nécessaires à leur traçabilité selon ACL.

### Priorité en l’absence de cible

Une cible explicite fixe le point de départ. Sans cible, confronter
l’inventaire OpenSpec aux RUNs du change, à leurs profils d’étapes,
à leurs reçus et aux rapports SGS. Inclure les changes ouverts et les
archives. Pour chaque candidat, indiquer l’écart, la référence qui
l’établit, les dépendances éventuelles et le prochain travail réalisable.

Prioriser d’abord le travail incomplet ou dont la couverture manque :
tâche requise du change ou d’une session absente, ouverte ou sans preuve,
étape obligatoire manquante, ou clôture attendue sans reçu. Examiner
ensuite la traçabilité incomplète : rapport SGS attendu absent, mesures
manquantes ou coût de session attendu absent. Appliquer le profil du RUN
et les règles du rapport. Une étape facultative, un coût nul attesté ou
un N/A justifié ne constitue pas un écart. Une preuve indisponible reste
non vérifiable. Ne jamais déduire une exécution ou un coût des cases seules.

Retenir un candidat prioritaire qui peut progresser. À gravité égale,
privilégier un change actif cohérent, puis le plus ancien écart attesté.
Signaler les dépendances qui empêchent encore les autres candidats.
Si aucun candidat éligible ne ressort du scan, restituer ce constat.

### Second inventaire autour de la cible

Dès que la cible, explicite ou choisie, est déterminée, faire un second
inventaire du référentiel complet centré sur elle. Comparer les exigences
canoniques et les deltas, les tâches et leurs preuves, les dépendances
et les liens entrants des changes actifs et archivés. Chercher les changes
qui peuvent compléter ou regrouper la même portée, même s’ils n’ont pas
été classés dans la première sélection.

Pour chaque rapprochement, justifier le recouvrement, la part reprise
et le travail restant. Maintenir hors du lot les changes indépendants
et les correspondances ambiguës. Garder la cible comme point de départ.
Soumettre le lot proposé et ses limites à la validation du développeur.

## 2. Proposition de factorisation

Regrouper les archives candidates par périmètre, capacité ou
fonctionnalité. Justifier chaque regroupement, ses limites, ses
dépendances et la priorité proposée. Privilégier un change actif
cohérent. Éviter les changes concurrents portant les mêmes exigences.
Présenter les archives indépendantes et les recouvrements ambigus à
conserver. L’absence de regroupement pertinent est un résultat valide.

Pour chaque archive, établir une correspondance vers le ou les changes
de remplacement pour toutes les exigences encore applicables, tâches
validées ou ouvertes, décisions, preuves et contributions SGS.
Identifier les exigences supersédées avec leur justification et leur
provenance. Une preuve absente ou un critère modifié exige une nouvelle
validation. Reporter la provenance et les preuves sans simuler
d’exécution ni cocher de tâche encore ouverte. Pour chaque pièce utile,
consigner le chemin d’origine, sa destination et la preuve d’intégrité.
Présenter les liens à rediriger vers un document ou une section équivalente,
ainsi que les chemins dont le retrait sera demandé.

## 3. Réalisation par lots approuvés

Soumettre la proposition au développeur avant toute écriture. Pour chaque lot
cohérent approuvé, ouvrir un seul change d’accueil et un seul RUN. Le dossier
du change d’accueil porte l’inventaire, les décisions et les correspondances
du lot. Pour des résultats indépendants, proposer des lots distincts.

Proposer un intitulé et un identifiant OpenSpec décrivant l’action et le
résultat attendu des tâches. Utiliser cet identifiant comme base du RUN,
avec un suffixe de date ou d’unicité si nécessaire. Construire les noms à
partir des objectifs du lot. Les préfixes automatiques tirés du prompt, du
projet ou de l’identifiant d’une archive source sont interdits. Vérifier
l’unicité dans les changes actifs et archivés avant soumission.

Rattacher le RUN et appliquer les 12 étapes. Archiver l’accueil à l’étape 9
après qualification des tâches, des preuves et des liens. Préserver les
octets, empreintes, RUNs et reçus des pièces utiles. Réécrire les liens
entrants avec leurs cibles finales. Déclarer avant effet les seuls chemins
de retrait approuvés dans `archive_retirements`, avec le chemin final
de l’archive d’accueil de ce RUN.

Une archive partiellement reprise reste en place. Amender son `tasks.md`
sous réservation dans une section « Reprise partielle », en indiquant pour
chaque tâche reprise son identifiant, la destination et la preuve, puis les
tâches restantes. Préserver les libellés, identifiants et cases historiques.
Le rapport SGS reste rattaché à l’archive conservée. Ne déclarer cette
archive ni dans `archive_retirements` ni dans une prise en charge SGS.

Tout essai écrit exclusivement dans l’atelier CAB sous `/tmp`. À l’étape 9,
réconcilier les chemins archivés et qualifier leurs empreintes. Vérifier
le nettoyage à l’étape 10, y compris pour les essais TED. Indexer les
chemins finaux à l’étape 11 et suivre la publication autorisée.

Appliquer « Remplacement et retrait d’une archive » d’ACL. Préparer
pour chaque archive les correspondances entre chemins, codes, sous-lots,
tâches, preuves, contributions SGS et destinations. Le remplacement suit
ses propres codes attestés ou repères provisoires. Les codes retirés
restent réservés au titre de leur attribution d’origine.

## 4. Retrait et réconciliation du rapport global

Avant le retrait, présenter les chemins exacts, leurs remplacements, les
preuves de couverture et les effets Git et SGS. Attendre la validation
explicite du développeur pour chaque lot de retrait. Relire les documents,
la qualification de l’étape 9 du même RUN, le SGS et les preuves hors SGS.
Contrôler les liens actifs et les correspondances ACL. Une pièce manquante
ou une tâche non reprise maintient l’archive et explique le reste à traiter.

Préparer `historique/reprise.json` pour toutes les tâches d’origine et
`historique/sgs.json` pour les contributions des seules archives entièrement
reprises. Une tâche encore ouverte à l’origine doit avoir une preuve de
qualification de sa destination. Pour une ancienne tâche sans numéro,
consulter `statistics.archive.tasks` avec le projet, le RUN et le chemin
canonique de l’archive. Inscrire la référence `legacy-…` retournée dans
`historique/reprise.json` sans renuméroter les tâches historiques.
Reporter aussi les contributions déjà hébergées par une archive remplacée.
Pour une publication projet, synchroniser SGS après archivage de l’accueil.

À l’étape 10 Nettoyage du RUN d’accueil, produire l’aperçu CAB par archive
et comparer ses preuves à l’autorisation. Confirmer seulement les retraits
couverts. Consulter le même reçu. En cas de retrait acquis et de recalcul en
échec, reprendre la réconciliation SGS seule sur ce reçu. Un état `UNKNOWN`
interdit le rejeu. La publication autorisée de l’étape 11 couvre ensemble
l’accueil, les amendements et les retraits. Si elle s’interrompt, garder le
même RUN et les reçus de retrait existants jusqu’à sa clôture.

Sous GIT, CAB retire à l’étape 10 dans le worktree isolé. Le reçu
`WORKTREE_RETIRED` atteste les suppressions à inclure dans l’index.
Si la révision qualifiée a changé, revenir à l’étape 7, revalider l’archive
existante et relire le reçu à l’étape 10. À l’étape 11, indexer les
suppressions exactes avec le remplacement et les amendements. CAB
réconcilie la copie principale et SGS après vérification des forges.
En cas de réconciliation en attente, reprendre par le reçu de retrait
existant avant de valider la Clôture.

Vérifier le reçu `COMPLETED`, l’absence de l’ancien chemin comme
source active et l’absence de son ancienne rubrique de change
autonome dans le `STATISTICS.md` global. Les mesures historiques
apparaissent une seule fois sous le change d’accueil, avec leur
provenance. Vérifier l’empreinte du global régénéré par CAB. Ne
modifier aucun rapport SGS à la main. Vérifier de nouveau les cibles des
liens après retrait et la réservation historique dans le registre et la carte.
Restituer les lots traités, les archives conservées,
les liens vérifiés et les reçus. Un RUN bloqué conserve son état et les
reçus de sa tentative. La réussite d’un autre RUN garde sa propre provenance.
