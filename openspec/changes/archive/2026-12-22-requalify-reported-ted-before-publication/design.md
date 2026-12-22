# Nouvelle qualification après report

Le propriétaire habilité présente un identifiant stable, l’empreinte du
report et la référence de la décision. CAB vérifie le reçu, le worktree et
les effets sous verrou. Le report antérieur est conservé dans le reçu.

À version identique, la nouvelle référence est le Web reporté et le
worktree correspondant. Après CABU, la référence est le paquet attesté et
le dépôt canonique. CAB reconstruit puis compare les octets Web, conserve
le schéma vérifié et reporte dans le candidat les sources du report précédent.
Les migrations déjà enregistrées sont vérifiées dans PostgreSQL et peuvent
être redéployées comme fichiers de runtime. La seconde qualification
conserve le schéma et rejoue aucune opération SQL de migration.

Le report compare aussi l’empreinte des sources reportées à la reprise.
Toute modification non attestée, preuve périmée ou émission Git empêche la
reprise. Le contrôle final exige les preuves de la nouvelle révision.
