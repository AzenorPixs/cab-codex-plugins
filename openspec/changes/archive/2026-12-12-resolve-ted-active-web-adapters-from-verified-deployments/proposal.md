## Pourquoi

Le prévol TED doit reconnaître un adaptateur Web dont le rattachement au
déploiement actif est vérifiable. L’adaptateur intégré du portail CAB dépend
actuellement de l’événement de déclenchement de CABU après clôture, même
lorsque le paquet installé et sa livraison peuvent être rapprochés.

## Changements

- Résoudre le rattachement à partir de la version et de l’empreinte du
  paquet dont l’installation et la livraison sont vérifiées.
- Distinguer une preuve d’installation indisponible, une livraison non
  retrouvée ou étrangère, et un rattachement ambigu.
- Conserver la priorité des adaptateurs déclarés sur l’hôte et les contrôles
  du consommateur actif, de la construction et de la restauration.

## Qualification

La recette couvre les preuves produites par CABU manuel et automatique,
les refus sur preuves insuffisantes ou divergentes et le parcours d’un
adaptateur administré. Le prévol actif du RUN de reproduction sera
revérifié après livraison et activation.
