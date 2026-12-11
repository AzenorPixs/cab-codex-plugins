## Contexte

La projection exploite des journaux authentifiés et des fenêtres de passage. Elle persiste ensuite les usages et les coûts sous les verrous existants du RUN et de la session.

## Décisions

- Le chemin lié reste la source nominale. Si le fichier manque, l’index du compte sélectionne le seul SID. L’inspection vérifie le propriétaire, le projet et l’en-tête. Le couple périphérique et inode prouve un déplacement simple. En cas de divergence, il faut une preuve supplémentaire de continuité avant toute projection.
- Un relevé peut citer plusieurs appels de pilotage. Quand leurs passages diffèrent, l’heure native de la réponse peut choisir une seule fenêtre parmi les candidats prouvés. Une corrélation inconnue ou des fenêtres encore ambiguës maintiennent le relevé au niveau natif.
- Les bornes de modèle proviennent des observations natives. La projection des coûts peut être rejouée après la clôture pour réconcilier des segments encore ouverts. Un segment absent ou une couverture réellement interrompue laisse les catégories concernées inconnues.
- Le balayage existant recalcule les projections, avec les clés d’événements existantes. Les journaux, les statistiques maîtresses et le schéma PostgreSQL ne nécessitent aucune modification.

## Qualification

Couvrir le déplacement, le refus d'une identité divergente, les corrélations simples et ambiguës, les fenêtres de fin de passage, les coûts de session, OpenCode et le recalcul répété.

## Preuves de qualification

- PostgreSQL isolé, reçu CAB 2265 : trois régressions réussies. Déplacement à identité constante, remplacement refusé, choix unique ou ambigu par réponse, projection du total de session, idempotence et compteurs OpenCode.
- OpenSpec strict, reçu CAB 2266 : change valide.
- Chromium, reçu CAB 2268 : routes des sessions archivées et du détail RUN sur le frontend empaqueté avec réponses de test, montant, zéro, tiret et motif d’indétermination observés.
- Qualification historique en lecture seule : 244 passages ont retrouvé une source à identité constante, dont 23 candidats à une attribution. Pour 62 passages la continuité manque. Les 8 passages à corrélation ambiguë restent indéterminés. Pour les 13 passages dont les compteurs étaient observés mais le coût absent, 12 deviennent calculables et un reste inconnu.
- Les prescriptions générales d’AGENTS et de CODING_RULES s’appliquent aux deux corrections Python. PROJECT, TECHNICAL et README conservent leurs descriptions du cycle et des mesures natives. BUILD et DEVOPS conservent le même parcours de qualification et de livraison. DEVELOPMENT_MAP reste une cartographie des lots existants, sans nouveau code de lot dans le périmètre validé.
