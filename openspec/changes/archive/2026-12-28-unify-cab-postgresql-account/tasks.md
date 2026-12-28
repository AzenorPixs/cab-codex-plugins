## Réalisation

- [x] Configurer une identité PostgreSQL unique à l’amorçage et convertir une installation existante sans perte ni modification du périmètre Electric.
- [x] Faire utiliser `cab_app` à Django, à la sauvegarde et à Electric. Aligner l’administration et la documentation.

## Qualification

- [x] Qualifier sur PostgreSQL isolé l’installation neuve, la conversion répétée, la propriété, la sauvegarde restaurable et le repli.
- [x] Vérifier la reprise réelle d’Electric, les données existantes, le slot et les colonnes publiées.
- [x] Valider OpenSpec et examiner la cohérence documentaire avant archivage.

Le reçu CAB 3641 couvre deux tests sur PostgreSQL 17 isolé. Il atteste la reprise du même abonnement et du slot Electric, la restauration du dump applicatif et la restauration du dump préconversion sur un deuxième cluster, avec les propriétaires historiques et la reconnexion de l’ancien compte Electric. Le reçu CAB 3642 atteste la validation OpenSpec stricte.

La revue relie `PROJECT.md` et `TECHNICAL.md` à l’identité unique et au proxy de projections. `BUILD.md` décrit la mise à niveau et le repli contrôlé. `README.md` décrit le compte affiché dans l’administration. Les outils et versions référencés dans `DEVOPS.md` restent applicables.
