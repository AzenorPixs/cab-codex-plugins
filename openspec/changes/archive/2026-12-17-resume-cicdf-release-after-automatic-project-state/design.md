# Reprise de la release sur le reçu d’origine

L’aperçu administratif rapproche l’identité du projet et de la livraison, le plan figé, l’étape de release et sa progression, les reçus de commit, d’envoi et de build, les autres releases et les références distantes. Il identifie l’événement unique d’initialisation automatique situé après le gel de la configuration et avant l’échec.

La preuve de configuration inverse l’ajout canonique du seul jalon en mémoire. Le digest normalisé antérieur doit être exactement celui du plan. La réapplication canonique doit restituer les octets observés. Le parcours vérifie aussi le digest courant et les identités cibles, y compris le registre. Il conserve le plan figé comme preuve de la livraison d’origine.

L’application relit les preuves sous verrou et compare l’empreinte attendue. Elle conserve l’étape échouée et sa progression dans la preuve de reprise, enregistre l’autorité, la justification et l’identifiant stable, puis autorise la seule release en cause. Le worker vérifie les préconditions de reprise avant de publier le même artefact. Il poursuit avec les vérifications, la restitution et la clôture habituelles.

Une nouvelle lecture avec la même intention restitue le même reçu. Un conflit d’intention, un effet incertain ou une rupture de preuve conserve le blocage. La recette observe le scénario à trois forges, un second contexte pertinent et les frontières d’interruption.
