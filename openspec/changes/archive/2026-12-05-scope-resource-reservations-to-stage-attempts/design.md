## Propriété et acquisition

Le lot appartient au RUN et au numéro de tentative attribué à l’ouverture.
L’agent fournit les chemins littéraux à écrire et les ressources exclusives
autorisés. Le serveur réserve tout le lot dans une transaction avant les
tâches d’entrée. Une étape sans écriture ni ressource exclusive fournit un
lot vide. Une extension ouvre une nouvelle tentative selon le cadrage.

Le registre PostgreSQL et sa projection Electric restent les sources de
consultation des baux actifs. La propriété de tentative est portée par les
enregistrements sources pour rester vérifiable après l’échéance du bail.
Une acquisition rejetée pour contention ne conserve aucune réservation
partielle. Après restitution du lot sortant, une nouvelle demande d’entrée
peut présenter le même lot sans rejouer les effets passés.

## Frontière et clôture

La restitution vérifie les opérations en cours, les effets incertains et
les preuves de nettoyage des bancs utilisés. Une transaction conserve les
empreintes d’écriture nécessaires à l’indexation, libère les baux de la
tentative et enregistre la preuve de restitution. La suppression des lignes
projetées reste immédiate. La restitution de frontière ne crée pas d’avis.
La qualification ultérieure du fichier vérifie encore les octets et
l’absence d’une réservation concurrente. Le scellement de la clôture et
la restitution de l’étape 12 sont atomiques.

## Compatibilité et qualification

La migration est additive et le profil est choisi à l’admission des nouveaux
RUN. Les anciens baux et RUN conservent leur interprétation. Un retour à
l’ancien profil s’applique aux futures admissions après résolution des
tentatives actives du nouveau profil. L’étape 10 conserve sa vérification
de l’atelier et des preuves de nettoyage et son inventaire en lecture seule.
En TED, les points de restauration et les empreintes persistent. Chaque
passage concerné acquiert et contrôle de nouveau l’accès exclusif au déploiement.
