## Why

CAB configure aujourd’hui des identifiants PostgreSQL distincts pour le service, les migrations et Electric. Les sauvegardes réutilisent l’identifiant de migration. La gestion de l’installation et de ses mots de passe doit être ramenée à un seul identifiant.

## What Changes

- Utiliser `cab_app` pour les connexions applicatives, les migrations Django, les sauvegardes logiques et la réplication Electric.
- Attribuer à `cab_app` la propriété de la base CAB et de ses objets applicatifs et de réplication, ainsi que l’attribut PostgreSQL de réplication.
- Convertir les installations existantes lors de la configuration du paquet, en conservant les données, la publication, ses colonnes et le slot Electric valide.
- Présenter un seul identifiant et un seul mot de passe PostgreSQL dans l’administration.

## Sources

- `fix-electric-migration-and-post-publication-evidence` fournit la reprise idempotente de l’inscription des projections. Sa requalification de clôture reste dans l’archive source.
- `fix-electric-slot-restart` fournit la préservation du slot valide et le diagnostic des slots incompatibles.
- `support-postgresql-17-18-migration` encadre la compatibilité des versions et la reprise de réplication. La migration de version majeure reste dans l’archive source.
