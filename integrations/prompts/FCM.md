# Factorisation contrôlée des changes OpenSpec archivés

Version : 0.0.2

## 1. Inventaire en lecture seule

Résoudre les références dans le catalogue actif. Vérifier la racine du
projet et appliquer son cadrage, le protocole et le mandat CAB actifs.
Inventorier intégralement la configuration et les spécifications
canoniques OpenSpec, les changes ouverts et les archives. Examiner les
deltas, tâches, preuves, rapports SGS, liens et dépendances. Vérifier
les usages dans les cadrages et le code lorsque nécessaire. Signaler
les lectures impossibles et respecter les exclusions du projet.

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
d’exécution ni cocher de tâche encore ouverte. Indiquer les liens
entrants à mettre à jour et les chemins dont le retrait sera demandé.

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
Tout essai écrit exclusivement dans l’atelier CAB sous `/tmp`. À l’étape 9, réconcilier les chemins archivés et
qualifier leurs empreintes. Indexer les chemins finaux après ouverture de
l’étape 11, puis suivre le commit et la publication autorisés. Vérifier
le nettoyage obligatoire à l’étape 10, y compris pour les essais TED.

## 4. Retrait et réconciliation du rapport global

Avant le retrait, présenter les chemins exacts, leurs remplacements,
les preuves de couverture et les effets Git et SGS. Attendre la
validation explicite du développeur pour chaque lot de retrait. Relire
la version effective des documents et vérifier la couverture complète,
les reçus de clôture et les rapports des remplacements. Si l’un des
éléments manque ou diverge, maintenir l’archive et signaler la cause.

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
modifier aucun rapport SGS à la main. Restituer les lots traités,
les archives conservées et les reçus correspondants.
