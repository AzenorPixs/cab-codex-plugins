## Why

L’alignement guidé vérifie une sauvegarde et la conserve après suppression
sans fusion. Un administrateur peut vouloir effacer cette copie dans
le même parcours, une fois le retrait effectivement constaté.

## What Changes

Ajouter une décision explicite de suppression sans fusion avec purge
de la sauvegarde du reçu. Conserver les protections et preuve de
restauration avant retrait. Permettre la reprise de la seule purge.
Réutiliser les contrôles du change guide-and-recover-branch-alignment
en conservant ses preuves et les scénarios existants.
