# Conception

La table actions conserve le statut courant. Une suppression déplace le Markdown dans le dossier privé de corbeille. La projection de contenu est retirée de PostgreSQL et la ligne Delete conserve son identité et son chemin. Le lien de la fiche ouvre le Markdown de la corbeille en lecture seule. La restauration rétablit le Markdown et le statut inactif. Le code reste réservé à son identité.

Le paquet livre les versions initiales à 0.0.1. Une mise à niveau ajuste une seule fois la déclaration des fichiers actifs existants, en conservant leur contenu. Electric relaie les changements de statut et de version.

L’export utilise la prévisualisation et les contrôles de destination existants. Pour les deux familles, les chemins sont préfixés par prompts et mandates.
