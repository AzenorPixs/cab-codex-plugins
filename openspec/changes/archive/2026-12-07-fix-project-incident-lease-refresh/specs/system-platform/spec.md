## ADDED Requirements

### Requirement: Affichage de l’échéance des baux d’incident

Le registre global et le registre par projet MUST mettre à jour le tableau et
la fiche ouverte à l’échéance d’un bail. Ils MUST recalculer cette échéance
lorsque le registre reçoit un renouvellement. La disponibilité du flux Electric
MUST être propre à l’abonnement courant. Le repli HTTP périodique MUST
s’arrêter lorsque cet abonnement est opérationnel.

#### Scenario: Échéance sans événement Electric

- **WHEN** la date d’échéance d’un bail visible est atteinte sans événement Electric
- **THEN** le tableau et la fiche ouverte indiquent l’expiration.

#### Scenario: Renouvellement d’un bail

- **WHEN** le registre relit une échéance prolongée à la suite d’un signal Electric
- **THEN** la nouvelle échéance est affichée et l’ancienne échéance est annulée.

#### Scenario: Retour rapide au projet précédent

- **WHEN** l’utilisateur change de projet puis revient avant que le nouveau flux soit prêt
- **THEN** la disponibilité et les échéances du premier abonnement ne sont plus utilisées
- **AND** le repli HTTP s’arrête dès que l’abonnement courant devient opérationnel.
