# Tâches

- [x] T1. Admettre en aperçu la seule initialisation automatique attestée avec inverse et réapplication canoniques, digests, identités d’artefact et références distantes vérifiés.
- [x] T2. Appliquer sous verrou sur le reçu d’origine, avec justification, identifiant stable et conservation du plan et de l’échec.
- [x] T3. Reprendre uniquement la release concernée et poursuivre les vérifications, la restitution et la clôture normales.
- [x] T4. Qualifier sur HVP1 les trois dépôts et registres isolés, le second contexte, les refus, la perte de réponse, la concurrence et les interruptions.
- [x] T5. Vérifier la documentation de reprise et préparer la livraison du correctif avec la version proposée par CAB.

Le 17 décembre 2026, `STAGE-1204-10-reprise-release-hvp1` a terminé avec un code 0 sur HVP1. Son empreinte est `e0725ab63cfa1ead6f0cf1e9f84782cac6dbd66da8280cba72bfe8e0b8a921f8`. Le moteur Docker de l’hôte a publié sur des registres OCI isolés, avec des adaptateurs de test pour les forges. Le contrôle CAB a vérifié les objets OCI, les références Git, les reçus de reprise et les 11 tests ciblés. La version publique `4.22.3` a été alignée par CAB.

Après qualification et archivage, la livraison CICDF et l’activation CABU sont contrôlées dans le RUN correctif. Les preuves et commandes du déclarant sont ensuite soumises à une validation distincte avant tout effet métier.
