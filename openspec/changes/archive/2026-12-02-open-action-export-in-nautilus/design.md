## Ouverture native

Le bouton transmet la famille et sa destination à CAB. Le service authentifie
l’administrateur, contrôle le chemin et crée si nécessaire le dossier par
défaut dans son espace d’état. Un emplacement personnalisé absent donne un
message dans l’interface.

Le navigateur reçoit un lien temporaire pour le gestionnaire de protocole
fourni par le paquet Debian. Le lien contient un identifiant opaque sans
chemin. Le lanceur déclare le lien au socket Unix de CAB, qui consomme
l’autorisation une fois. Le lanceur lance Nautilus avec un argument URI,
sous le compte de la session graphique. Les dossiers d’état de CAB peuvent
passer par GVfs et l’autorisation GNOME. Les droits Unix restent inchangés.

Le lancement demande le navigateur sur la Debian de CAB. Le navigateur
peut afficher sa demande de confirmation pour un protocole externe.
