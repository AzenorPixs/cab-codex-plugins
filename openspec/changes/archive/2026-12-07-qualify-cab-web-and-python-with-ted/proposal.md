# Qualifier le frontend et le backend du paquet CAB sous TED

Code non attribué.

## Why

Le profil du paquet CAB accepte les correspondances Python. Un RUN Incidents
touchant aussi le frontend a reçu `ted-package-files-invalid`. Après le repli
sur les sources, le portail de l’hôte servait toujours le paquet précédent.

## What Changes

- Admettre les chemins frontend du mandat et les combiner au runtime Python de la même copie privée.
- Vérifier le manifeste, les deux charges utiles installées et le build de référence avant d’accepter le candidat.
- Exposer une prévisualisation du rendu de qualification sur l’hôte et l’état du portail installé.
- Corréler build, essai navigateur, aperçu, revue, report et nettoyage.

## Impact

- Capacité `coding-session-autonomy`, service et mandat TED, route de prévisualisation.
- La mise en service générale du paquet suit le reçu CABU.
