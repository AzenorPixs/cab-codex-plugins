## Tâches reprises

- [x] 1. Stocker les destinations dans PostgreSQL et vérifier les valeurs par défaut et la reprise de l’ancien réglage.
- [x] 2. Vérifier la répartition des exports, le diff, les conflits et le rattachement de l’aperçu aux destinations.
- [x] 3. Afficher les deux champs et vérifier l’ouverture des dossiers dans Chromium et Firefox. Critère rouvert pour Nautilus.
- [x] 4. Vérifier OpenSpec en mode strict, les cadrages et la cohérence des interfaces du change d’origine.

## Correctif

- [x] 5. Fournir l’intégration Debian et vérifier l’ouverture native, le contrôle du chemin et la consommation unique.
- [x] 6. Revalider le canon et la recette de l’export avec le lancement Nautilus.

[Provenance et preuves du change d’origine](historique/PROVENANCE.md)

## Preuves du correctif

- Contrôle CAB 1547, six scénarios PostgreSQL. Vérifie la création des
  défauts, le refus distant, l’expiration, l’usage unique et les URI
  transmises à Nautilus. Les contrôles d’export d’origine sont repris.
- Contrôle CAB 1548, Chromium et Firefox. Les deux commandes transmettent
  le lien natif, sans vue intermédiaire. L’export conjoint reste viable.
- Contrôle CAB 1549, canon `action-catalog` strict. Validation stricte du
  change et du fichier desktop. Le lanceur a exécuté Nautilus réel dans
  GNOME pour le dossier de qualification avec une autorisation de test.
