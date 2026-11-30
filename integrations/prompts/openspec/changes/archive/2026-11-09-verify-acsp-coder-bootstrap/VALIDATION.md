# Qualification documentaire — cadrage ACSP

Date : 9 novembre 2026. Change : `verify-acsp-coder-bootstrap`, code non
attribué. Réalisation en SCM direct, sans lancement de pilotage ou délégation.

## Résultat et portée

CISMP 0.8 et ISMP 0.7 portent le même bloc de cadrage avant leur JOB.
Le dossier et l'index viennent de DEVOPS.md ; l'orchestrateur lit et transmet
la source intégrale, puis vérifie les traces corrélées et l'accusé avant le
premier mandat métier. La nouvelle session et la reprise suivent leurs règles
de renouvellement, et les mandats/comptes rendus conservent la référence active.
ACSP 0.6 et les prompts directs restent inchangés. Version projet observée
avant livraison : 1.0.11 ; livraison visée : 1.0.12.

La qualification ci-dessous porte sur les prescriptions documentaires. Elle
ne prouve pas la transmission effective dans une session pilotée passée ou
future. Aucun reçu natif ni aucune compréhension du codeur ne sont inventés.

## Revue des onze scénarios du delta

| Scénario | Règle effectivement vérifiée dans les deux prompts |
|---|---|
| Référentiel externe déclaré | Résoudre dossier et index via DEVOPS.md, identifier ACSP et lire la source courante |
| Résolution impossible | Suspendre le métier de cette session, signaler la limite et poursuivre les autres travaux indépendants autorisés |
| Transport nécessitant plusieurs parties | Transmettre le contenu complet et vérifier ordre/complétude, sans résumé ou troncature |
| Accusé sans trace vérifiable | Accusé seul, affirmation textuelle et empreinte recopiée insuffisants ; aucune preuve inventée |
| Source et chargement concordants | Traces corrélées projet/change/RUN/session et source ; vérifier avant mandat, sous autres autorisations ; empreinte distincte de compréhension |
| Amorçage sans autorisation métier | Lecture/cadrage n'autorise ni code ni accès métier supplémentaire |
| Nouveau codeur dans le même RUN | Refaire le cadrage propre à la nouvelle session, sans reçu emprunté |
| Reprise inchangée et vérifiée | Vérifier session, source, preuve et présence des règles ; conserver une preuve valable sans répétition inutile |
| Source modifiée ou contexte perdu | Recharger et revérifier avant le prochain mandat concerné ; relire DEVOPS.md après régénération |
| Écart constaté dans un compte rendu | Référence du cadrage dans les mandats ; suspendre les opérations concernées jusqu'à correction/revalidation sans rejouer un effet incertain |
| Protocole technique différent | Mécanismes du protocole résolu via AGENTS.md ; aucune API, commande ou dépendance CAB imposée |

Il s'agit de onze cas de revue documentaire, pas de onze exécutions LLM.

## Contrôles exécutés

- OpenSpec strict du change : réussi ; global strict avant archivage : 9/9.
- Comparaison en mémoire : blocs de cadrage identiques, uniques et situés
  avant JOB dans les deux prompts ; versions CISMP 0.8 et ISMP 0.7 vérifiées.
- Aucun `PROMPTS/ACSP.md` ni « Le développeur a fourni » dans ces deux prompts.
- Empreintes hors cible inchangées, dont ACSP, SCM, SCMP, CISM et ISM ; canon
  inchangé avant synchronisation. Les exigences préexistantes sont comparées
  après l'archivage pour vérifier les seuls ajouts autorisés.
- UTF-8/LF sur 14 fichiers avant ce rapport : réussi ; git diff --check réussi.
- Le premier contrôle de parité a révélé que le bloc extrait d'ISMP incluait
  son introduction métier ; positionnement harmonisé avant JOB et nouveau
  contrôle réussi, avec conservation de cette introduction.

ACSP observé : version 0.6, 61 245 octets, SHA-256
`1f57a0fe999c85733a67d4daca6760dbda78125299d95e6422501143cbc9c61c`.
Cette mesure identifie la source locale contrôlée ; elle ne constitue pas
un reçu de transmission à une session codeur.

## Matrice documentaire

| Fichier | État et justification |
|---|---|
| AGENTS.md | Inchangé : ordre de lecture, résolution du protocole et droits conservés |
| PROJECT.md | Mis à jour : cadrage obligatoire propre à CISMP/ISMP |
| TECHNICAL.md | Mis à jour : source, chargement et contrôle d'application ; transport laissé au protocole |
| BUILD.md | Mis à jour : contrôles et limites de qualification du cadrage |
| DEVOPS.md | Inchangé : dossier/index et binaire OpenSpec déjà déclarés |
| DEVELOPMENT_MAP.md | Amendement ciblé au change, avec état et preuves |
| README.md | Mis à jour : description de l'obligation de cadrage |
| INDEX.md | Références aux deux contrats, sans généralisation aux autres prompts |
| CHANGELOG.md | Entrée 1.0.12 et deux versions de prompts |
| Canon de coordination | Quatre exigences ajoutées à la synchronisation éligible ; anciennes exigences à préserver |
| Registre des codes | Entrée provisoire du change, sans code attribué ni renumérotation |

## Autorisations et collecte

Inventaire SCM initial : dépôt propre, aucun travail préexistant à inclure.
Les deux autres changes actifs sont préservés. Aucune modification de plugin,
de protocole technique, d'infrastructure ou de configuration sensible.

Moteur SGS installé 2.4.43 vérifié. Session Codex directe sans orchestrateur ;
compteurs natifs exhaustifs, durée imputable au change, tokens et coûts non
collectés, laissés indisponibles. La source native du chat est rattachée à
template ; aucun binding runtime concordant avec prompts n'est inventé.
Aucun état runtime CAB n'est créé, nettoyage technique non applicable.
Le rapport individuel est produit par le moteur après archivage, avec les
seules preuves disponibles ; le delta global reste une opération distincte.

## Finalisation

Synchronisation, archivage, rapport individuel et suivi sont vérifiés après
leurs commandes respectives. La validation d'éligibilité ne remplace pas la
preuve de ces effets. La livraison 1.0.12 et ses destinations sont vérifiées
séparément dans la session.

### Effets constatés après archivage

Archivage réussi le 9 novembre 2026 ; quatre exigences ajoutées et quinze
préexistantes comparées à l'état initial, identiques. Rapport individuel
STATISTICS.md créé par le moteur SGS, six sections et absence de candidat
vérifiées. Le delta global échoue avec « Schéma de registre incompatible ;
SGS manuel requis » : couple préservé, reconstruction distincte à mandater.
Aucun bilan BLOCKER.md/BLOCKERS.md à retirer et aucun état runtime créé.
Carte et registre actualisés vers l'archive ; livraison 1.0.12 à vérifier
séparément sans déduire son succès du seul code de retour CI/CD.
