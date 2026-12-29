## Provenance

Le change réutilise la reconstruction de référence et les protections du renouvellement inutilisé décrites dans `2026-12-15-refresh-ted-preflight-after-host-update`. Les archives existantes conservent leurs preuves et leurs parcours de mise à jour, d’amendement et de restauration.

## Admission

Le rebase à version identique réutilise les mêmes chemins cadrés et le même adaptateur. Le candidat doit reproduire la génération du consommateur actif. Ses préimages doivent correspondre à celles du prévol initial. En cas de contrôleur d’état, les empreintes du runtime et du schéma doivent aussi rester identiques. CAB conserve le reçu précédent et ne bascule aucune ressource pendant le renouvellement.

## Validation

Vérifier le renouvellement réussi, la génération inchangée, un marqueur divergent, une préimage différente, une édition ou un essai déjà engagé et les refus de qualification de la génération.

## Reprise de la livraison dans la même session

La livraison CICD reprend l’index PENDING laissé par le RUN direct de développement bloqué. CAB compare sous verrou la base et les empreintes du projet, vérifie l’absence d’index matérialisé, de réservation active et d’effet, puis relève les empreintes des fichiers copiés dans le worktree. L’événement de préparation conserve les empreintes de la source initiale.
