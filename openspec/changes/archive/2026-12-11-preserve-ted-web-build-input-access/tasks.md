## Réalisation

- [x] 1. Borner la collecte aux entrées publiques déclarées et transférer les octets vers l’atelier.
- [x] 2. Vérifier la copie d’un fichier en 0600, l’identité et les droits des deux côtés.
- [x] 3. Vérifier les refus concernant les liens, fichiers privés et chemins hors de la déclaration.

## Vérifications

OpenSpec strict et les quatre essais en atelier ont réussi
(`STAGE-1117-9-input-spec` et `STAGE-1117-9-input-copy`).
La copie des deux manifestes réels en 0600 du compte propriétaire vers
le compte du RUN a préservé les droits. Le build de référence ainsi
produit a reproduit l’empreinte du portail actif.
