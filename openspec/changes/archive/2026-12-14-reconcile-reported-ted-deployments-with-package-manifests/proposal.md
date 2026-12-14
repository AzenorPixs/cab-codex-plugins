# Réconcilier une génération TED reportée avec le manifeste du paquet

Un report TED vérifié peut laisser le portail actif sur une génération dont les sources sont reportées mais dont le paquet n'est pas encore installé. Le prévol confond aujourd'hui cet état attesté avec une dérive du paquet. Une vérification CABU fondée sur la version et la disponibilité ne détecte pas à elle seule une divergence des fichiers réellement installés.

La correction rapproche le manifeste, la génération active et le reçu de report, puis exige une preuve Python et Web après installation. Les exigences de restauration et les preuves des changes `support-ted-stateful-deployments`, `generalize-ted-stateful-plans`, `reconcile-debian-web-payload` et `prepare-verify-cab-debian-payload` sont conservées. Le cas `configure-coding-rules-publication-variables` fournit la reproduction.

La réconciliation s'effectue par publication du paquet issu des sources reportées, suivie de CABU. Les états et reçus TED restent conservés. Une installation non prouvée laisse le prévol suspendu.
