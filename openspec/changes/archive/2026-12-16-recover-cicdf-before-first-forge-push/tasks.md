# Tâches

- [x] 1. Spécifier les références attendues par forge.
- [x] 2. Implémenter les vérifications de remédiation.
- [x] 3. Qualifier la remédiation et les refus.

Reçu CAB 2871 sur HVP1. Trois références testées sur des dépôts nus locaux.
La recette associe la continuation du worker à un reçu de test et substitue
les écritures de persistance et la publication de releases. Le scénario Docker
reproduit un COPY manquant, puis vérifie le digest de l’image corrigée dans
un registre jetable. Digest observé
`sha256:6fcdf6d1b89099de1bd911560399a51b9014f3e5e6aaa765b4a3e39687546d8c`.
