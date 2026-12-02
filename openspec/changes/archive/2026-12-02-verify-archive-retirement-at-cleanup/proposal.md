# Vérifier le retrait des archives au Nettoyage

## Pourquoi

Le parcours autonome doit inclure un retrait légitime avant la publication.
Le retrait Export a été protégé lorsqu’un recalcul SGS a été admis entre
deux contrôles. Le projet source et les preuves sont restés intacts.

## Rapport OpenSpec

Aucun change actif ne couvre le besoin. L’archive
`2026-12-01-retire-openspec-archive-and-refresh-statistics` a introduit le
retrait autonome historique, son interface et ses contrôles. Le présent
change étend son canon au cycle et à plusieurs remplacements. Ses preuves
restent valides et son retrait n’est pas dans le mandat. Les archives Export
et Nautilus illustrent un reçu précis à réconcilier après installation.
L’archive de la Corbeille porte d’autres exigences et un historique SGS.
Le présent RUN ne retire aucune archive de réalisation.

## Changements

- Vérifier le manifeste des tâches validées et de leurs preuves au retrait.
- Rendre les reçus de retrait et de réconciliation SGS obligatoires pour
  valider le Nettoyage d’un RUN qui porte des retraits.
- Sérialiser l’admission SGS et la mutation du dossier.
- Réconcilier sur preuve le reçu Export déjà protégé, après activation.
