## Frontière de reprise

L’administrateur local peut obtenir un aperçu en lecture seule. La reprise vérifie l’étape et sa tentative, le reçu de clôture et ses documents, la provenance des contrôles et les états concurrents. Elle prend les verrous CAB de Git et des ressources et revalide l’empreinte avant la transition. Les parcours spécifiques déjà définis pour TED et les autres étapes restent disponibles.

L’application retire le reçu de la revue courante et conserve sa copie dans l’événement de clôture et dans la preuve de réouverture. Elle garde le passage actif et son résultat échoué. Le déclenchement éventuel d’une nouvelle tentative relève d’une action distincte. Un retour avec le même identifiant de demande restitue le même reçu.

Les archives de reprise après livraison, de réparation du worktree et de restauration TED conservent leurs preuves et leurs critères propres.
