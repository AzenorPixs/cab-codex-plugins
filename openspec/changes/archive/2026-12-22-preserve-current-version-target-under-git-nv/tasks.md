## Réalisation

- [x] 1. Corriger la décision de version sous Git NV et reconnaître la preuve historique sans écriture.
- [x] 2. Qualifier la publication sur une version courante, l’avance de version et les protections en cas de preuve incomplète.
- [x] 3. Valider et synchroniser le delta OpenSpec du correctif CCAB.

Sous-lot `preserve-current-version-target-under-git-nv`, code non attribué.

## Qualification CCAB

Incident `CCAB-NV-SAME-VERSION-20261222`. Les contrôles 3259 et 3260 valident
les six scénarios Python et le delta OpenSpec strict. La compilation des
modules a réussi. Le canon source a été comparé au SHA-256 du worktree avant
l’extraction temporaire de l’exigence, sans modifier les permissions.

Les tests vérifient également GITF, CICD, une cible différente, l’absence
de reçu, une écriture historique et une préparation ultérieure en attente.
Le retour du RUN déclarant est vérifié après livraison et activation CABU.
