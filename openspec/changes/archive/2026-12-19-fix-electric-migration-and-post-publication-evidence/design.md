# Conception

Django reste responsable des tables et des droits attachés à ces tables. La liste de publication est réconciliée par la transaction privilégiée de l’installateur, après validation des migrations et avant démarrage du service. Une relance peut reprendre l’inscription lorsque le schéma est déjà présent.

Les règles existantes conservent leurs empreintes historiques. Une règle de lecture de contenu peut déclarer une comparaison qui normalise les droits non exécutables, sous réserve de lisibilité par le propriétaire du projet.

Après une livraison terminée et vérifiée, une demande de requalification en clôture est autorisée uniquement pour une règle locale périmée aux entrées déclarées, vérifiées dans le commit livré et dans la source courante. CAB crée un atelier isolé, exécute la règle exacte, consigne le nouveau reçu puis retire cet atelier avant le scellement. Le commit, le tag et le reçu initial restent acquis. L’activation d’une version plus récente officiellement vérifiée empêche l’installation automatique d’une version antérieure.
