# Reprendre une release CICDF après initialisation automatique du jalon projet

Code de lot non attribué.

Une livraison peut figer sa configuration avant que CAB initialise `PROJECT_STATE`. La comparaison de configuration bloque alors une release avant l’inventaire et la connexion, tandis que Git, le build et des releases précédentes sont déjà acquis.

Étendre `git-delivery-recovery` pour permettre une reprise administrative sur le reçu d’origine, après preuve que le jalon automatique constitue le seul écart normalisé. Le RUN correctif est `SCM-CCAB-SYNSCOPE-GITLAB-PROJECT-STATE-20261217` sur HVP1. La recette utilise des dépôts et registres isolés.

Le dossier déclarant `ccab-synscope-gitlab-project-state-validation-001` motive le scénario. L’incident `ccab-cicdf-version-non-preparee-20261215` est une référence historique. Le traitement métier sur le poste déclarant et la résolution de l’incident relèvent d’une validation distincte.
