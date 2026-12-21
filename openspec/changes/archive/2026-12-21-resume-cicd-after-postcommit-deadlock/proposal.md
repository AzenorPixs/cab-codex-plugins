## Why

Une livraison CICD de portée change peut rester UNKNOWN après un interblocage PostgreSQL alors que le commit, le tag et la version du projet sont confirmés. Le parcours de reprise postcommit exclut le profil CICD non concurrent avant d’examiner ces preuves.

## What Changes

Admettre ce profil sur le même reçu quand le deadlock est attesté avant tout dispatch aval. Réutiliser la vérification des références, des réservations et des empreintes ainsi que la reprise après commit d’origine.
