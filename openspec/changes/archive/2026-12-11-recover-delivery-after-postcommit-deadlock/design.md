# Reprise après commit et avant le premier effet aval

Le parcours est borné aux livraisons concurrentes dont le worker a reçu 40P01, avec arrêt enregistré et aucune étape active. L’aperçu compare les états locaux et distants, l’alignement de version et l’absence de reçu ou de réservation aval. L’admission vérifie l’empreinte de l’aperçu et les identités sous verrou. Le worker natif repart après le commit attesté.

L’événement historique et les étapes déjà terminées sont conservés. Une demande identique retourne le reçu d’admission. Une divergence, une preuve manquante ou un effet aval déjà entamé garde la livraison protégée. La tentative de publication courante conserve la même référence.
