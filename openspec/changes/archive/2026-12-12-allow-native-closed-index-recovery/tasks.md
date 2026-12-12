## Réalisation

- [x] 1. Autoriser la seule demande native de libération sur RUN clos rattaché.
- [x] 2. Vérifier la commande API, les autres reprises et le refus d’un connecteur étranger.

## Vérifications

OpenSpec strict et quatre essais de l’API native ont réussi. La commande
autorise la seule libération d’index d’un RUN clos rattaché. Les autres
opérations sur RUN clos, la liaison étrangère et la divergence de source
native restent refusées.
Reçus `STAGE-1132-9-native-index-spec` et
`STAGE-1132-9-native-index-runtime`.
