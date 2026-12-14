# Généraliser les plans TED avec migration PostgreSQL

Le prévol d’une cible active doit pouvoir observer la révision courante après une migration antérieure. Le plan de cette migration ne doit plus déterminer les conditions d’admission des candidats suivants.

Ajouter un adaptateur local réutilisable et une admission déclarative par opération pour les changements de schéma PostgreSQL additifs et réversibles avec Electric. Conserver les adaptateurs existants et les opérations historiques. Le tableau Sessions fournit un cas de qualification de l’ajout de colonnes projetées.
