## Relevé de Dive

DIVE est une projection de l’état local. Elle est indisponible quand la version ne peut être vérifiée et revient à zéro quand l’installation disparaît. CAB relit la commande et sa provenance à l’actualisation. Les actions dans l’éditeur utilisent les confirmations et reçus du catalogue GitHub.

## Paquet Dive

Une installation neuve sélectionne le .deb de Dive pour l’architecture de l’hôte et le soumet aux mêmes contrôles de contenu, de provenance et de plan APT que la mise à jour. CAB vérifie le paquet et /usr/bin/dive après installation. La désinstallation du moteur Docker conserve Dive.

## Téléchargements

Le worker GitHub conserve les artefacts entrants dans des répertoires propres à chaque tentative sous /tmp. Le nettoyage accompagne la fin de l’opération et reprend les répertoires abandonnés sous le verrou du worker. Les copies installées et les reçus restent à leurs emplacements.
