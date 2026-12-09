# Preuve et reprise du même reçu

Le précontrôle charge les fonctions réellement requises par le commit avant préparation et création de la livraison. La reprise administrative conserve l’état UNKNOWN d’origine dans l’événement durable. Le CAS associe lot, index, références, reçu de version et étapes aval. Un nouvel identifiant borne le seul commit à exécuter. Toute divergence empêche la reprise.

Le secours a été testé en direct sur HVP1 : 409 a livré le commit 7b4c02c, publié sur les deux forges et activé par CABU 4.0.5. Le montage temporaire a été retiré.

## Sélection des tests suivis

La capture commune accepte les changements des chemins suivis par Git, y compris les suppressions indexées. Le contrôle de commit complet s’appuie sur l’arbre candidat et sa protection des artefacts de test. L’indexation et la livraison de change conservent leurs règles propres.
