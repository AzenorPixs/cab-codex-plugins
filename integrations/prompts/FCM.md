# Factorisation contrôlée des changes OpenSpec archivés

Version : 0.0.4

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

Soumettre la proposition au développeur avant toute écriture. Utiliser
un change OpenSpec de factorisation dédié pour tracer l’inventaire,
les lots, leurs décisions et leurs reçus. Reprendre ce change tant
qu’il reste ouvert pour poursuivre les lots approuvés. Pour une
campagne future après archivage, ouvrir un nouveau change de suivi et
référencer le précédent.

Pour chaque nouveau change de remplacement approuvé, créer un change
ouvert et lui rattacher un RUN CAB propre. Appliquer le cycle complet
des 12 étapes. Archiver à l’étape 9 puis obtenir la clôture du RUN à
l’étape 12 et vérifier son `STATISTICS.md` produit par SGS, avec son
empreinte. Conserver les preuves d’origine durant cette phase. Appliquer
les mandats SCM et de livraison seulement dans la portée autorisée.
Conserver les pièces de provenance dans le remplacement. Quand la pièce
est une preuve d’origine, conserver ses octets et son empreinte, ainsi que
le RUN et le reçu qui lui correspondent. Réécrire les liens entrants dans
les documents concernés dès que leur destination est connue. Vérifier que
les cibles et ancres existent sous les chemins finaux avant la clôture du
remplacement. Si une référence reste à réparer ou une pièce à conserver,
consigner le point et maintenir l’archive source.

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

Avant le retrait, présenter les chemins exacts, leurs remplacements,
les preuves de couverture et les effets Git et SGS. Attendre la
validation explicite du développeur pour chaque lot de retrait. Relire
la version effective des documents et vérifier la couverture complète,
les reçus de clôture, le SGS et les preuves hors SGS. Contrôler que les
liens actifs ne dépendent plus des chemins à retirer. Les mentions
historiques des chemins et des reçus restent conservées dans la provenance.
Si une correspondance ACL manque, un support nécessaire est inutilisable
ou l’un des autres éléments diverge, maintenir l’archive et signaler la
cause, même si l’aperçu CAB du retrait réussit.

Utiliser un RUN de retrait distinct des RUNs des remplacements. Déclarer
les correspondances exactes avec `archive_retirements`. Appliquer le
contrat de reprise SCM et la procédure CAB/SGS. Préparer
`historique/reprise.json` pour les tâches validées avec l’identifiant
du contrôle et ses preuves. Préserver les rapports et leurs empreintes
via `historique/sgs.json` dans les changes d’accueil. Reporter aussi les
contributions déjà hébergées par une archive remplacée.

À l’étape 10 Nettoyage, utiliser le prévol du retrait, puis confirmer
uniquement sur la base de son empreinte et de l’autorisation reçue.
Consulter le même reçu. En cas de retrait acquis et de recalcul en
échec, reprendre la réconciliation SGS seule selon ce reçu. Un état
`UNKNOWN` interdit le rejeu.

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
