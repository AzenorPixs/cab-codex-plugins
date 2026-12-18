## Admission

L’administrateur local utilise les commandes run.inspect_historical et
run.close_historical avec le chemin absolu worktree_root et l’identifiant
delivery_id, en plus des champs historiques. L’aperçu calcule l’empreinte
des preuves. La confirmation contrôle l’empreinte sous verrou Git.

La livraison source reste attachée à son RUN. Le reçu documentaire
enregistre son identifiant, le commit et les preuves, avec delivered=false
et normal_acceptance=false. Le mode historique sur le dépôt principal
conserve son contrat.
