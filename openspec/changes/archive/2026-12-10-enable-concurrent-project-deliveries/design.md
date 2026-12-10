## Réservations d’effet

PostgreSQL arbitre l’acquisition des ressources par le moteur. Chaque réservation d’effet identifie la livraison, l’étape, la ressource et les préconditions de l’écriture. L’intention est enregistrée avant l’appel externe. La reprise sur le même reçu peut libérer la réservation après constat concordant de l’effet ou de son absence. La disparition du worker conserve la protection.

Les anciennes livraisons actives ou incertaines reçoivent une protection conservatoire par projet lorsque le journal disponible ne permet pas de borner les ressources. Les preuves existantes de réconciliation demeurent opposables. La suppression de l’ancienne contrainte intervient lorsque les parcours de livraison, de reprise et de Fabrique appliquent les mêmes réservations. Un repli vers une version précédente du moteur exige un état compatible avec son unicité.

## Candidat et promotion

Le candidat conserve l’inventaire intégral admissible, la provenance des entrées, la tête attendue, les empreintes des index, la version et la révision qualifiée. Les builders travaillent à partir des entrées figées et conservent leurs sorties par reçu. La livraison vérifie les empreintes des artefacts utilisés.

Les références locales et distantes évoluent avec comparaison de la valeur attendue. Une tête avancée est réconciliée avec les mécanismes Git existants et les contrôles affectés sont renouvelés. La version et le tag sont liés au commit publié. Les opérations sur la configuration et le Changelog communs protègent leurs préimages.

Les releases versionnées, les pointeurs partagés et la rétention sont protégés à leurs frontières respectives. Une ancienne livraison qui termine tard peut conserver ses preuves de publication. Elle ne peut pas faire reculer un pointeur de promotion. CABU vérifie le paquet attesté et contrôle à nouveau sa version cible après acquisition du créneau d’installation.
