## Décision

Le contrôle cible les chemins publiés et les écritures indexées attribuées au RUN. Le moteur compare leur état avant le commit, leur contenu publié et leur état courant selon les règles de Git, y compris le mode exécutable lorsqu’il est suivi. Les rapports gérés par CAB sont suivis par leur propre parcours.

La projection applique seulement le delta sûr au moyen d’un index temporaire borné aux chemins concernés. L’index commun, les autres fichiers et les éditions locales divergentes sont préservés. Un diagnostic fournit la liste des chemins à réconcilier et une reprise liée à la même livraison.

La validation de Publication et la clôture exigent la concordance des sources imputables au RUN. Une tête ultérieure est admissible si les chemins concernés ont conservé leurs entrées Git. L’étape 12 garde le droit de produire les rapports CAB.
